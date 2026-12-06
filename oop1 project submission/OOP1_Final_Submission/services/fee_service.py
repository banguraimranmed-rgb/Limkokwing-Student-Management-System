from decimal import Decimal
from database import get_connection


class FeeService:
    """Records fee payments through a locked, atomic PostgreSQL procedure."""

    def record_payment(self, fee_id, amount, paid_by, received_by, receipt_no):
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("Payment must be greater than zero.")
        if not paid_by or not str(paid_by).strip():
            raise ValueError("Payer name is required.")
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                "CALL sp_record_fee_payment(%s, %s, %s, %s, %s, NULL)",
                (fee_id, amount, str(paid_by).strip(), received_by, receipt_no),
            )
            result = cur.fetchone()
            return result["p_payment_id"] if result else None
