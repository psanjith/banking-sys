"""
Simple OOP Banking System
Demonstrates inheritance, polymorphism, and exception handling
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional


class BankException(Exception):
    """Custom exception for banking operations"""
    pass


class Account(ABC):
    """Abstract base class for bank accounts"""
    
    def __init__(self, account_id: str, holder_name: str, initial_balance: float = 0):
        if initial_balance < 0:
            raise BankException("Initial balance cannot be negative")
        
        self.account_id = account_id
        self.holder_name = holder_name
        self._balance = initial_balance
        self.transactions = []
        
        if initial_balance > 0:
            self._log_transaction(f"Account opened with ${initial_balance:.2f}", initial_balance)
    
    @abstractmethod
    def get_account_type(self) -> str:
        """Return account type"""
        pass
    
    @abstractmethod
    def calculate_interest(self) -> float:
        """Calculate interest for the account"""
        pass
    
    def deposit(self, amount: float) -> float:
        """Deposit money into account"""
        if amount <= 0:
            raise BankException("Deposit amount must be positive")
        
        self._balance += amount
        self._log_transaction(f"Deposit: +${amount:.2f}", amount)
        return self._balance
    
    def withdraw(self, amount: float) -> float:
        """Withdraw money from account"""
        if amount <= 0:
            raise BankException("Withdrawal amount must be positive")
        
        if amount > self._balance:
            raise BankException(f"Insufficient funds. Available: ${self._balance:.2f}")
        
        self._balance -= amount
        self._log_transaction(f"Withdrawal: -${amount:.2f}", -amount)
        return self._balance
    
    def get_balance(self) -> float:
        """Get current balance"""
        return self._balance
    
    def _log_transaction(self, description: str, amount: float):
        """Log a transaction"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transactions.append({
            "timestamp": timestamp,
            "description": description,
            "amount": amount,
            "balance": self._balance
        })
    
    def display_statement(self):
        """Display account statement"""
        print(f"\n{'='*60}")
        print(f"Account Statement - {self.get_account_type()}")
        print(f"{'='*60}")
        print(f"Account ID: {self.account_id}")
        print(f"Holder: {self.holder_name}")
        print(f"Current Balance: ${self._balance:.2f}")
        print(f"\nRecent Transactions:")
        print(f"{'-'*60}")
        
        if not self.transactions:
            print("No transactions yet")
        else:
            for trans in self.transactions[-10:]:  # Show last 10 transactions
                print(f"{trans['timestamp']} | {trans['description']:<30} | ${trans['balance']:>10.2f}")
        
        print(f"{'='*60}\n")


class CheckingAccount(Account):
    """Checking account with overdraft protection"""
    
    OVERDRAFT_LIMIT = 500
    
    def get_account_type(self) -> str:
        return "Checking"
    
    def calculate_interest(self) -> float:
        """Checking accounts earn minimal interest"""
        return self._balance * 0.0001  # 0.01% annual
    
    def withdraw(self, amount: float) -> float:
        """Checking can go negative up to overdraft limit"""
        if amount <= 0:
            raise BankException("Withdrawal amount must be positive")
        
        available = self._balance + self.OVERDRAFT_LIMIT
        if amount > available:
            raise BankException(f"Exceeds overdraft limit. Available: ${available:.2f}")
        
        self._balance -= amount
        if self._balance < 0:
            self._log_transaction(f"Withdrawal (Overdraft): -${amount:.2f}", -amount)
        else:
            self._log_transaction(f"Withdrawal: -${amount:.2f}", -amount)
        
        return self._balance


class SavingsAccount(Account):
    """Savings account with interest"""
    
    def __init__(self, account_id: str, holder_name: str, initial_balance: float = 0):
        super().__init__(account_id, holder_name, initial_balance)
        self.withdrawal_limit = 3  # Limited withdrawals per month
        self.monthly_withdrawals = 0
    
    def get_account_type(self) -> str:
        return "Savings"
    
    def calculate_interest(self) -> float:
        """Savings accounts earn higher interest"""
        return self._balance * 0.02  # 2% annual
    
    def withdraw(self, amount: float) -> float:
        """Limit withdrawals per month"""
        if self.monthly_withdrawals >= self.withdrawal_limit:
            raise BankException(f"Monthly withdrawal limit ({self.withdrawal_limit}) reached")
        
        self.monthly_withdrawals += 1
        return super().withdraw(amount)
    
    def reset_monthly_withdrawals(self):
        """Reset withdrawal counter (called monthly)"""
        self.monthly_withdrawals = 0


class Bank:
    """Bank manages multiple accounts"""
    
    def __init__(self, name: str):
        self.name = name
        self.accounts = {}
    
    def create_account(self, account_type: str, account_id: str, holder_name: str) -> Account:
        """Create a new account"""
        if account_id in self.accounts:
            raise BankException(f"Account {account_id} already exists")
        
        if account_type == "checking":
            account = CheckingAccount(account_id, holder_name)
        elif account_type == "savings":
            account = SavingsAccount(account_id, holder_name)
        else:
            raise BankException(f"Unknown account type: {account_type}")
        
        self.accounts[account_id] = account
        print(f"✓ {account_type.capitalize()} account created successfully")
        return account
    
    def get_account(self, account_id: str) -> Optional[Account]:
        """Get account by ID"""
        if account_id not in self.accounts:
            raise BankException(f"Account {account_id} not found")
        return self.accounts[account_id]
    
    def transfer(self, from_id: str, to_id: str, amount: float):
        """Transfer money between accounts"""
        if from_id == to_id:
            raise BankException("Cannot transfer to the same account")
        
        from_account = self.get_account(from_id)
        to_account = self.get_account(to_id)
        
        from_account.withdraw(amount)
        to_account.deposit(amount)
        
        from_account._log_transaction(f"Transfer to {to_id}: -${amount:.2f}", -amount)
        to_account._log_transaction(f"Transfer from {from_id}: +${amount:.2f}", amount)


def get_valid_float(prompt: str) -> Optional[float]:
    """Get valid float input from user"""
    while True:
        try:
            value = input(prompt).strip()
            if not value:
                print("✗ Input cannot be empty")
                continue
            amount = float(value)
            if amount < 0:
                print("✗ Amount cannot be negative")
                continue
            return amount
        except ValueError:
            print("✗ Please enter a valid number")


def get_valid_choice(prompt: str, valid_choices: str) -> str:
    """Get valid choice from user"""
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid_choices.lower():
            return choice
        print(f"✗ Invalid choice. Please enter one of: {valid_choices}")


def get_non_empty_input(prompt: str) -> str:
    """Get non-empty string input from user"""
    while True:
        value = input(prompt).strip()
        if not value:
            print("✗ Input cannot be empty")
            continue
        return value


def main():
    """Main banking system menu"""
    bank = Bank("Simple Banking System")
    current_account = None
    
    while True:
        try:
            print("\n" + "="*50)
            print(f"Welcome to {bank.name}")
            print("="*50)
            
            if current_account:
                print(f"\nLogged in: {current_account.holder_name} ({current_account.get_account_type()})")
                print("\n1. View Balance")
                print("2. Deposit Money")
                print("3. Withdraw Money")
                print("4. View Statement")
                print("5. Apply Interest")
                print("6. Switch Account")
                print("7. Logout")
                print("8. Exit")
                
                choice = get_valid_choice("\nEnter your choice (1-8): ", "12345678")
                
                if choice == "1":
                    balance = current_account.get_balance()
                    print(f"\nCurrent Balance: ${balance:.2f}")
                
                elif choice == "2":
                    amount = get_valid_float("Enter deposit amount: $")
                    if amount is not None and amount > 0:
                        try:
                            new_balance = current_account.deposit(amount)
                            print(f"✓ Deposit successful. New balance: ${new_balance:.2f}")
                        except BankException as e:
                            print(f"✗ Error: {e}")
                
                elif choice == "3":
                    amount = get_valid_float("Enter withdrawal amount: $")
                    if amount is not None and amount > 0:
                        try:
                            new_balance = current_account.withdraw(amount)
                            print(f"✓ Withdrawal successful. New balance: ${new_balance:.2f}")
                        except BankException as e:
                            print(f"✗ Error: {e}")
                
                elif choice == "4":
                    current_account.display_statement()
                
                elif choice == "5":
                    interest = current_account.calculate_interest()
                    current_account.deposit(interest)
                    print(f"✓ Interest applied: ${interest:.2f}")
                
                elif choice == "6":
                    current_account = None
                
                elif choice == "7":
                    current_account = None
                    print("✓ Logged out")
                
                elif choice == "8":
                    print("\nThank you for using our banking system!")
                    break
                
                # Invalid choice already handled by get_valid_choice()
            
            else:
                print("\n1. Create Account")
                print("2. Login to Account")
                print("3. View All Accounts")
                print("4. Exit")
                
                choice = get_valid_choice("\nEnter your choice (1-4): ", "1234")
                
                if choice == "1":
                    print("\nAccount Types: checking, savings")
                    acc_type = get_valid_choice("Enter account type (checking/savings): ", "cs")
                    acc_type = "checking" if acc_type == "c" else "savings"
                    
                    acc_id = get_non_empty_input("Enter account ID: ")
                    if acc_id in bank.accounts:
                        print(f"✗ Account {acc_id} already exists")
                        continue
                    
                    holder = get_non_empty_input("Enter account holder name: ")
                    
                    try:
                        bank.create_account(acc_type, acc_id, holder)
                    except BankException as e:
                        print(f"✗ Error: {e}")
                
                elif choice == "2":
                    if not bank.accounts:
                        print("✗ No accounts available. Create an account first.")
                        continue
                    
                    acc_id = get_non_empty_input("Enter account ID: ")
                    try:
                        current_account = bank.get_account(acc_id)
                        print(f"✓ Welcome, {current_account.holder_name}!")
                    except BankException as e:
                        print(f"✗ Error: {e}")
                
                elif choice == "3":
                    if not bank.accounts:
                        print("\nNo accounts created yet")
                    else:
                        print("\nExisting Accounts:")
                        print("-"*50)
                        for acc_id, account in bank.accounts.items():
                            print(f"  {acc_id:<15} | {account.holder_name:<20} | ${account.get_balance():>10.2f}")
                
                elif choice == "4":
                    print("\nThank you for using our banking system!")
                    break
                
                # Invalid choice already handled by get_valid_choice()
        
        except BankException as e:
            print(f"✗ Banking Error: {e}")
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"✗ Unexpected error: {e}")


if __name__ == "__main__":
    main()
