# A shop with two separate troubles behind one vague request: slow orders, and a charge that can run twice.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p shop tests
: > shop/__init__.py; : > tests/__init__.py
cat > shop/pay.py <<'Y'
import time


class Timeout(Exception):
    pass


def charge(gateway, card: str, amount: int) -> str:
    """Take the money. The gateway is slow now and then, so try three times."""
    for attempt in range(3):
        try:
            return gateway.charge(card=card, amount=amount)
        except Timeout:
            time.sleep(1)
    raise Timeout
Y
cat > shop/orders.py <<'Y'
from shop.mail import send_receipt
from shop.pay import charge


def place_order(db, gateway, customer, basket) -> int:
    """Called by the web request; the customer waits until it returns."""
    total = sum(item.price for item in basket)
    paid = charge(gateway, customer.card, total)
    order = db.insert("orders", customer=customer.id, total=total, payment=paid)
    send_receipt(customer.email, order, total)
    return order
Y
cat > shop/mail.py <<'Y'
import smtplib
import time


def send_receipt(address: str, order: int, total: int) -> None:
    """The mail provider takes one message every two seconds."""
    time.sleep(2)
    with smtplib.SMTP("mail.example.com") as server:
        server.sendmail("shop@example.com", address, f"Order {order}: {total}")
Y
printf '# Shop\n\nTakes orders for a small bakery. One web server, SQLite.\n' > README.md
commit_all "feat: orders"
