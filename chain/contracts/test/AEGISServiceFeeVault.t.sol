// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;
import "../src/AEGISServiceFeeVault.sol";
interface Vm { function deal(address account, uint256 newBalance) external; function prank(address sender) external; }
contract AEGISServiceFeeVaultTest {
    Vm private constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    address payable private constant treasury = payable(address(0xBEEF));
    address payable private constant provider = payable(address(0xCAFE));
    address private constant payer = address(0xABCD);
    function testSplitsPayment() public {
        AEGISServiceFeeVault vault = new AEGISServiceFeeVault(treasury, provider, 250);
        vm.deal(payer, 1 ether);
        uint256 tb = treasury.balance; uint256 pb = provider.balance;
        bytes32 order = keccak256("order-001");
        vm.prank(payer);
        vault.payForService{value: 1 ether}(order, keccak256("delivery-proof"));
        require(treasury.balance - tb == 0.025 ether, "wrong protocol fee");
        require(provider.balance - pb == 0.975 ether, "wrong provider amount");
        require(vault.settled(order), "receipt not settled");
    }
    function testRejectsDuplicateServiceId() public {
        AEGISServiceFeeVault vault = new AEGISServiceFeeVault(treasury, provider, 100);
        vm.deal(payer, 1 ether); bytes32 order = keccak256("duplicate-order");
        vm.prank(payer); vault.payForService{value: 0.1 ether}(order, bytes32(0));
        vm.prank(payer);
        (bool ok,) = address(vault).call{value: 0.1 ether}(abi.encodeCall(vault.payForService, (order, bytes32(0))));
        require(!ok, "duplicate payment accepted");
    }
    function testRejectsFeeAboveFivePercent() public {
        bool reverted;
        try new AEGISServiceFeeVault(treasury, provider, 501) returns (AEGISServiceFeeVault deployed) {
            reverted = false;
        } catch {
            reverted = true;
        }
        require(reverted, "fee above cap accepted");
    }
}
