"""
classes_basics.py — BankAccount class demonstrating core OOP fundamentals.

Covers:
- __init__ and instance variables
- Instance methods
- Class variables (shared across all instances)
- @property for controlled attribute access
- Transaction history as a read-only property
"""

from datetime import datetime


class BankAccount:
    """A simple bank account with deposit, withdrawal, and history tracking."""

    # Class variable: shared across all BankAccount instances
    total_accounts: int = 0
    _interest_rate: float = 0.02  # 2% annual interest

    def __init__(self, owner: str, initial_balance: float = 0.0) -> None:
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")
        self._owner = owner
        self._balance = initial_balance
        self._transactions: list[dict] = []

        BankAccount.total_accounts += 1

        if initial_balance > 0:
            self._transactions.append(
                {
                    "type": "initial_deposit",
                    "amount": initial_balance,
                    "balance_after": initial_balance,
                    "timestamp": datetime.now().isoformat(),
                }
            )

    # ------------------------------------------------------------------ #
    #  Properties (controlled read access, no direct mutation)            #
    # ------------------------------------------------------------------ #

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def balance(self) -> float:
        return self._balance

    @property
    def transaction_history(self) -> list[dict]:
        """Return a copy so callers cannot mutate internal state."""
        return list(self._transactions)

    # ------------------------------------------------------------------ #
    #  Instance methods                                                   #
    # ------------------------------------------------------------------ #

    def deposit(self, amount: float) -> None:
        """Add funds to the account."""
        if amount <= 0:
            raise ValueError(f"Deposit amount must be positive, got {amount}.")
        self._balance += amount
        self._record("deposit", amount)

    def withdraw(self, amount: float) -> None:
        """Remove funds from the account."""
        if amount <= 0:
            raise ValueError(f"Withdrawal amount must be positive, got {amount}.")
        if amount > self._balance:
            raise ValueError(
                f"Insufficient funds: balance is {self._balance:.2f}, "
                f"attempted to withdraw {amount:.2f}."
            )
        self._balance -= amount
        self._record("withdrawal", amount)

    def get_balance(self) -> float:
        """Return the current balance (alias for the property)."""
        return self._balance

    def apply_interest(self) -> float:
        """Apply annual interest to the balance and return the interest earned."""
        interest = round(self._balance * self._interest_rate, 2)
        self._balance += interest
        self._record("interest", interest)
        return interest

    # ------------------------------------------------------------------ #
    #  Class method                                                       #
    # ------------------------------------------------------------------ #

    @classmethod
    def get_total_accounts(cls) -> int:
        """Return the number of BankAccount instances ever created."""
        return cls.total_accounts

    @classmethod
    def set_interest_rate(cls, rate: float) -> None:
        if not (0 <= rate <= 1):
            raise ValueError("Interest rate must be between 0 and 1.")
        cls._interest_rate = rate

    # ------------------------------------------------------------------ #
    #  Private helper                                                     #
    # ------------------------------------------------------------------ #

    def _record(self, tx_type: str, amount: float) -> None:
        self._transactions.append(
            {
                "type": tx_type,
                "amount": amount,
                "balance_after": self._balance,
                "timestamp": datetime.now().isoformat(),
            }
        )

    # ------------------------------------------------------------------ #
    #  Dunder methods                                                     #
    # ------------------------------------------------------------------ #

    def __repr__(self) -> str:
        return (
            f"BankAccount(owner={self._owner!r}, balance={self._balance:.2f})"
        )

    def __str__(self) -> str:
        return f"Account owned by {self._owner} — Balance: ${self._balance:,.2f}"


# --------------------------------------------------------------------------- #
#  Demo                                                                        #
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    print("=" * 55)
    print("BankAccount Demo")
    print("=" * 55)

    alice = BankAccount("Alice", initial_balance=1000.00)
    bob = BankAccount("Bob")

    print(f"Total accounts opened: {BankAccount.get_total_accounts()}")
    print(alice)
    print(bob)

    # Deposits and withdrawals
    alice.deposit(500)
    alice.withdraw(200)
    bob.deposit(750)

    print("\nAfter transactions:")
    print(f"  Alice: ${alice.get_balance():,.2f}")
    print(f"  Bob:   ${bob.get_balance():,.2f}")

    # Apply interest
    earned = alice.apply_interest()
    print(f"\nAlice earned ${earned:.2f} in interest.")
    print(f"Alice new balance: ${alice.balance:,.2f}")

    # Transaction history
    print("\nAlice's transaction history:")
    for tx in alice.transaction_history:
        print(f"  [{tx['type']:>20}]  amount={tx['amount']:>8.2f}  "
              f"balance_after={tx['balance_after']:>10.2f}")

    # Error handling
    print("\nError handling examples:")
    try:
        alice.withdraw(9999)
    except ValueError as e:
        print(f"  Caught expected error: {e}")

    try:
        BankAccount("Charlie", initial_balance=-100)
    except ValueError as e:
        print(f"  Caught expected error: {e}")

    # repr vs str
    print(f"\nrepr: {repr(alice)}")
    print(f"str:  {str(alice)}")
