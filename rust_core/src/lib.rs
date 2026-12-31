use pyo3::prelude::*;

fn normalize_address(value: &str) -> Option<String> {
    let value = value.trim();
    if value.is_empty() {
        return None;
    }
    Some(value.to_ascii_lowercase())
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
    let auth_token = match normalize_address(auth_token) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "AUTH_TOKEN_MISSING"),
    };
    let receipt_token = match normalize_address(receipt_token) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "RECEIPT_TOKEN_MISSING"),
    };
    let auth_recipient = match normalize_address(auth_recipient) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "AUTH_RECIPIENT_MISSING"),
    };
    let receipt_recipient = match normalize_address(receipt_recipient) {
        Some(v) => v,
        None => return ("NOT_EVALUABLE", "RECEIPT_RECIPIENT_MISSING"),
    };
    let auth_amount = auth_amount_raw.trim();
    let receipt_amount = receipt_amount_raw.trim();
    if auth_amount.is_empty() || receipt_amount.is_empty() {
        return ("NOT_EVALUABLE", "AMOUNT_MISSING");
    }
    if !auth_amount.bytes().all(|b| b.is_ascii_digit())
        || !receipt_amount.bytes().all(|b| b.is_ascii_digit())
    {
        return ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER");
    }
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

    const TOKEN: &str = "0xAbCd";
    const RECIPIENT: &str = "0x1234";

    fn baseline() -> (&'static str, &'static str) {
        compare_fields(42161, TOKEN, RECIPIENT, "1000000", 42161, "0xabcd", RECIPIENT, "1000000")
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
    fn amount_is_compared_as_raw_integer_text() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "010", 42161, TOKEN, RECIPIENT, "10"),
            ("MISMATCH", "AMOUNT_RAW_MISMATCH")
        );
    }

    #[test]
    fn missing_fields_are_not_evaluable() {
        assert_eq!(
            compare_fields(42161, "", RECIPIENT, "1", 42161, TOKEN, RECIPIENT, "1"),
            ("NOT_EVALUABLE", "AUTH_TOKEN_MISSING")
        );
    }

    #[test]
    fn non_integer_amount_is_not_evaluable() {
        assert_eq!(
            compare_fields(42161, TOKEN, RECIPIENT, "1.0", 42161, TOKEN, RECIPIENT, "1.0"),
            ("NOT_EVALUABLE", "AMOUNT_NOT_UNSIGNED_INTEGER")
        );
    }
}
