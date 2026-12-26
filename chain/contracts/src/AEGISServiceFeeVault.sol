// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @notice Minimal, transparent service-fee split for AEGIS testnets.
/// @dev Not a network gas-fee module, bridge, escrow, or production-audited contract.
contract AEGISServiceFeeVault {
    uint16 public immutable protocolFeeBps;
    address payable public immutable treasury;
    address payable public immutable provider;
    mapping(bytes32 => bool) public settled;
    uint256 private locked = 1;

    event ServicePaid(bytes32 indexed serviceId, address indexed payer, bytes32 indexed evidenceHash, uint256 grossAmount, uint256 protocolFee, uint256 providerAmount);
    error InvalidAddress(); error InvalidFee(); error EmptyPayment(); error AlreadySettled(); error TransferFailed(); error ReentrantCall();

    constructor(address payable treasury_, address payable provider_, uint16 feeBps_) {
        if (treasury_ == address(0) || provider_ == address(0)) revert InvalidAddress();
        if (feeBps_ > 500) revert InvalidFee();
        treasury = treasury_; provider = provider_; protocolFeeBps = feeBps_;
    }

    /// @notice Pay for an identified service; the protocol share is disclosed in the event receipt.
    function payForService(bytes32 serviceId, bytes32 evidenceHash) external payable {
        if (msg.value == 0) revert EmptyPayment();
        if (settled[serviceId]) revert AlreadySettled();
        if (locked != 1) revert ReentrantCall();
        locked = 2; settled[serviceId] = true;
        uint256 fee = (msg.value * protocolFeeBps) / 10_000;
        uint256 providerAmount = msg.value - fee;
        (bool providerOk,) = provider.call{value: providerAmount}("");
        if (!providerOk) revert TransferFailed();
        if (fee != 0) {
            (bool treasuryOk,) = treasury.call{value: fee}("");
            if (!treasuryOk) revert TransferFailed();
        }
        emit ServicePaid(serviceId, msg.sender, evidenceHash, msg.value, fee, providerAmount);
        locked = 1;
    }
}
