use pyo3::prelude::*;

fn normalize_evm_address(value: &str) -> Option<String> {
    let bytes = value.as_bytes();
    if bytes.len() != 42 || bytes.get(0..2) != Some(&b"0x"[..]) {
        return None;
    }
    if !bytes[2..].iter().all(|b| b.is_ascii_hexdigit()) {
        return None;
    }
    Some(value.to_ascii_lowercase())
}

fn validate_raw_amount(value: &str) -> Result<&str, &'static str> {
    if value.is_empty() {
        return Err("AMOUNT_MISSING");
    }
    if !value.bytes().all(|b| b.is_ascii_digit()) {
        return Err("AMOUNT_NOT_UNSIGNED_INTEGER");
    }
    if value.len() > 1 && value.starts_with('0') {
        return Err("AMOUNT_NOT_CANONICAL");
    }
    if value == "0" {
        return Err("AMOUNT_ZERO_NOT_ALLOWED");
    }
    Ok(value)
}

fn compare_fields(
    auth_chain_id: u64,
    auth_token: &str,
    auth_recipient: &str,
    auth_amount_raw: &str,
    receipt_chain_id: u64,
    receipt_token: &str,
    receipt_recipient: &str,
    receipt_amount_raw: &str,
) -> (&'static str, &'static str) {
    if auth_chain_id == 0 || receipt_chain_id == 0 {
        return ("NOT_EVALUABLE", "CHAIN_ID_INVALID");
    }
    let auth_token = match normalize_evm_address(auth_token) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "AUTH_TOKEN_INVALID"),
    };
    let receipt_token = match normalize_evm_address(receipt_token) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "RECEIPT_TOKEN_INVALID"),
    };
    let auth_recipient = match normalize_evm_address(auth_recipient) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "AUTH_RECIPIENT_INVALID"),
    };
    let receipt_recipient = match normalize_evm_address(receipt_recipient) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "RECEIPT_RECIPIENT_INVALID"),
    };
    let auth_amount = match validate_raw_amount(auth_amount_raw) {
        Ok(v) => v,
        Err(reason) => return ("NOT_EVALUABLE", reason),
    };
    let receipt_amount = match validate_raw_amount(receipt_amount_raw) {
        Ok(v) => v,
        Err(reason) => return ("NOT_EVALUABLE", reason),
    };
    if auth_chain_id != receipt_chain_id {
        return ("MISMATCH", "CHAIN_ID_MISMATCH");
    }
    if auth_token != receipt_token {
        return ("MISMATCH", "TOKEN_MISMATCH");
    }
    if auth_recipient != receipt_recipient {
        return ("MISMATCH", "RECIPIENT_MISMATCH");
    }
    if auth_amount != receipt_amount {
        return ("MISMATCH", "AMOUNT_RAW_MISMATCH");
    }
    ("MATCH", "ALL_FIELDS_MATCH")
}

#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn compare_transfer(
    auth_chain_id: u64,
    auth_token: &str,
    auth_recipient: &str,
    auth_amount_raw: &str,
    receipt_chain_id: u64,
    receipt_token: &str,
    receipt_recipient: &str,
    receipt_amount_raw: &str,
) -> (&'static str, &'static str) {
    compare_fields(
        auth_chain_id, auth_token, auth_recipient, auth_amount_raw,
        receipt_chain_id, receipt_token, receipt_recipient, receipt_amount_raw,
    )
}

#[pymodule]
fn aegis_rust_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(compare_transfer, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::compare_fields;

    const TOKEN: &str = "0xAbCd000000000000000000000000000000001234";
    const RECIPIENT: &str = "0x123400000000000000000000000000000000abcd";

    fn baseline() -> (&'static str, &'static str) {
        compare_fields(
            42161, TOKEN, RECIPIENT, "1000000",
            42161, "0xabcd000000000000000000000000000000001234",
            RECIPIENT, "1000000",
        )
    }

    #[test]
    fn exact_match_ignores_address_case() {
        assert_eq!(baseline(), ("MATCH", "ALL_FIELDS_MATCH"));
    }

    #[test]
    fn chain_mismatch_is_rejected() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 1, TOKEN, RECIPIENT, "1"),
            ("MISMATCH", "CHAIN_ID_MISMATCH")
        );
    }

    #[test]
    fn recipient_mismatch_is_rejected() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161, TOKEN,
                "0x999900000000000000000000000000000000abcd", "1"),
            ("MISMATCH", "RECIPIENT_MISMATCH")
        );
    }

    #[test]
    fn token_mismatch_is_rejected() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161,
                "0x999900000000000000000000000000000000abcd", RECIPIENT, "1"),
            ("MISMATCH", "TOKEN_MISMATCH")
        );
    }

    #[test]
    fn amount_is_compared_as_raw_integer_text() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "10", 42161, TOKEN, RECIPIENT, "11"),
            ("MISMATCH", "AMOUNT_RAW_MISMATCH")
        );
    }

    #[test]
    fn malformed_evm_address_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, "0xAbCd", RECIPIENT, "1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_TOKEN_INVALID")
        );
    }

    #[test]
    fn noncanonical_amount_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "010", 42161, TOKEN, RECIPIENT, "10"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_CANONICAL")
        );
    }

    #[test]
    fn zero_amount_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "0", 42161, TOKEN, RECIPIENT, "0"),
            ("NOT_EVALUABLE", "AMOUNT_ZERO_NOT_ALLOWED")
        );
    }

    #[test]
    fn missing_fields_are_not_evaluable() {
        assert_eq!(
            compare_fields(42161, "", RECIPIENT, "1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_TOKEN_INVALID")
        );
    }

    #[test]
    fn non_integer_amount_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1.0", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn zero_chain_id_is_not_evaluable() {
        assert_eq!(
            compare_fields(0, TOKEN, RECIPIENT, "1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "CHAIN_ID_INVALID")
        );
    }

    // Fail-closed edge-case matrix. Whitespace is rejected rather than silently normalized.
    #[test]
    fn rejects_whitespace_in_token_address() {
        assert_eq!(
            compare_fields(42161, " 0xAbCd000000000000000000000000000000001234", RECIPIENT, "1",
                42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_TOKEN_INVALID")
        );
    }

    #[test]
    fn rejects_uppercase_hex_prefix() {
        assert_eq!(
            compare_fields(42161, "0XAbCd000000000000000000000000000000001234", RECIPIENT, "1",
                42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_TOKEN_INVALID")
        );
    }

    #[test]
    fn rejects_non_hex_address_character() {
        assert_eq!(
            compare_fields(42161, "0xgggg000000000000000000000000000000001234", RECIPIENT, "1",
                42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_TOKEN_INVALID")
        );
    }

    #[test]
    fn rejects_short_recipient_address() {
        assert_eq!(
            compare_fields(42161, TOKEN, "0x1234", "1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_RECIPIENT_INVALID")
        );
    }

    #[test]
    fn rejects_invalid_receipt_token() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161, "bad", RECIPIENT, "1"),
            ("NOT_EVALUABLE", "RECEIPT_TOKEN_INVALID")
        );
    }

    #[test]
    fn rejects_invalid_receipt_recipient() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161, TOKEN, "bad", "1"),
            ("NOT_EVALUABLE", "RECEIPT_RECIPIENT_INVALID")
        );
    }

    #[test]
    fn rejects_empty_amount() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_MISSING")
        );
    }

    #[test]
    fn rejects_signed_amount() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "+1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn rejects_negative_amount() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "-1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn rejects_scientific_notation_amount() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1e6", 42161, TOKEN, RECIPIENT, "1000000"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn rejects_amount_with_whitespace() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, " 1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn rejects_amount_with_trailing_whitespace() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1 ", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn rejects_decimal_amount() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1.5", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }

    #[test]
    fn receipt_zero_amount_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161, TOKEN, RECIPIENT, "0"),
            ("NOT_EVALUABLE", "AMOUNT_ZERO_NOT_ALLOWED")
        );
    }

    #[test]
    fn receipt_leading_zero_amount_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "10", 42161, TOKEN, RECIPIENT, "010"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_CANONICAL")
        );
    }

    #[test]
    fn receipt_chain_zero_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 0, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "CHAIN_ID_INVALID")
        );
    }

    #[test]
    fn exact_match_does_not_treat_different_chain_ids_as_equal() {
        assert_eq!(
            compare_fields(1, TOKEN, RECIPIENT, "1", 42161, TOKEN, RECIPIENT, "1"),
            ("MISMATCH", "CHAIN_ID_MISMATCH")
        );
    }

    #[test]
    fn different_amount_digit_length_is_mismatch() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "999", 42161, TOKEN, RECIPIENT, "1000"),
            ("MISMATCH", "AMOUNT_RAW_MISMATCH")
        );
    }

    #[test]
    fn token_case_is_normalized_without_changing_address_bytes() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161,
                "0xabcd000000000000000000000000000000001234", RECIPIENT, "1"),
            ("MATCH", "ALL_FIELDS_MATCH")
        );
    }

    #[test]
    fn recipient_case_is_normalized_without_changing_address_bytes() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161, TOKEN,
                "0x123400000000000000000000000000000000ABCD", "1"),
            ("MATCH", "ALL_FIELDS_MATCH")
        );
    }

    #[test]
    fn valid_large_raw_amount_is_compared_as_text() {
        let large = "115792089237316195423570985008687907853269984665640564039457584007913129639935";
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, large, 42161, TOKEN, RECIPIENT, large),
            ("MATCH", "ALL_FIELDS_MATCH")
        );
    }

    #[test]
    fn large_raw_amount_difference_is_detected_exactly() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT,
                "115792089237316195423570985008687907853269984665640564039457584007913129639935",
                42161, TOKEN, RECIPIENT,
                "115792089237316195423570985008687907853269984665640564039457584007913129639934"),
            ("MISMATCH", "AMOUNT_RAW_MISMATCH")
        );
    }

    #[test]
    fn receipt_amount_missing_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1", 42161, TOKEN, RECIPIENT, ""),
            ("NOT_EVALUABLE", "AMOUNT_MISSING")
        );
    }

}
