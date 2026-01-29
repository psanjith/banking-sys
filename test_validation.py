#!/usr/bin/env python3
"""Test script for banking system validation"""

from bank import Bank, BankException

def test_validation():
    """Test input validation"""
    bank = Bank("Test Bank")
    
    print("=" * 70)
    print("BANKING SYSTEM VALIDATION TEST RESULTS")
    print("=" * 70)
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Create accounts
    tests_total += 1
    print("\n[Test 1] Account Creation - Valid Checking Account")
    try:
        checking = bank.create_account("checking", "CHK001", "Alice")
        print("   ✓ PASS: Checking account created successfully")
        tests_passed += 1
    except BankException as e:
        print(f"   ✗ FAIL: {e}")
    
    # Test 2: Duplicate account
    tests_total += 1
    print("\n[Test 2] Duplicate Account Rejection")
    try:
        bank.create_account("checking", "CHK001", "Bob")
        print("   ✗ FAIL: Should have rejected duplicate account")
    except BankException as e:
        print(f"   ✓ PASS: Correctly rejected - {e}")
        tests_passed += 1
    
    # Test 3: Invalid account type
    tests_total += 1
    print("\n[Test 3] Invalid Account Type Rejection")
    try:
        bank.create_account("invalid", "ACC001", "Charlie")
        print("   ✗ FAIL: Should have rejected invalid account type")
    except BankException as e:
        print(f"   ✓ PASS: Correctly rejected - {e}")
        tests_passed += 1
    
    # Test 4: Negative deposit
    tests_total += 1
    print("\n[Test 4] Negative Deposit Rejection")
    try:
        checking.deposit(-100)
        print("   ✗ FAIL: Should have rejected negative deposit")
    except BankException as e:
        print(f"   ✓ PASS: Correctly rejected - {e}")
        tests_passed += 1
    
    # Test 5: Zero deposit
    tests_total += 1
    print("\n[Test 5] Zero Deposit Rejection")
    try:
        checking.deposit(0)
        print("   ✗ FAIL: Should have rejected zero deposit")
    except BankException as e:
        print(f"   ✓ PASS: Correctly rejected - {e}")
        tests_passed += 1
    
    # Test 6: Valid deposit
    tests_total += 1
    print("\n[Test 6] Valid Deposit")
    try:
        checking.deposit(1000)
        print(f"   ✓ PASS: Deposit accepted, new balance: ${checking.get_balance():.2f}")
        tests_passed += 1
    except BankException as e:
        print(f"   ✗ FAIL: {e}")
    
    # Test 7: Negative withdrawal
    tests_total += 1
    print("\n[Test 7] Negative Withdrawal Rejection")
    try:
        checking.withdraw(-50)
        print("   ✗ FAIL: Should have rejected negative withdrawal")
    except BankException as e:
        print(f"   ✓ PASS: Correctly rejected - {e}")
        tests_passed += 1
    
    # Test 8: Insufficient funds
    tests_total += 1
    print("\n[Test 8] Insufficient Funds Check")
    try:
        checking.withdraw(5000)
        print("   ✗ FAIL: Should have rejected withdrawal exceeding balance")
    except BankException as e:
        print(f"   ✓ PASS: Correctly rejected - {e}")
        tests_passed += 1
    
    # Test 9: Savings account with withdrawal limits
    tests_total += 1
    print("\n[Test 9] Savings Account with Withdrawal Limits")
    try:
        savings = bank.create_account("savings", "SAV001", "Bob")
        savings.deposit(5000)
        savings.withdraw(1000)
        savings.withdraw(1000)
        savings.withdraw(1000)
        savings.withdraw(500)  # This should trigger the limit error
        print("   ✗ FAIL: Should have rejected 4th withdrawal (limit is 3/month)")
    except BankException as e:
        print(f"   ✓ PASS: Correctly enforced limit - {e}")
        tests_passed += 1
    
    # Test 10: Transfer validation
    tests_total += 1
    print("\n[Test 10] Valid Transfer Between Accounts")
    try:
        bank.transfer("CHK001", "SAV001", 500)
        print(f"   ✓ PASS: Transfer succeeded")
        print(f"      Checking balance: ${checking.get_balance():.2f}")
        print(f"      Savings balance: ${savings.get_balance():.2f}")
        tests_passed += 1
    except BankException as e:
        print(f"   ✗ FAIL: {e}")
    
    # Final Results
    print("\n" + "=" * 70)
    print(f"TEST RESULTS: {tests_passed}/{tests_total} PASSED")
    if tests_passed == tests_total:
        print("✓ ALL VALIDATION TESTS PASSED!")
    else:
        print(f"✗ {tests_total - tests_passed} TESTS FAILED")
    print("=" * 70)

if __name__ == "__main__":
    test_validation()
