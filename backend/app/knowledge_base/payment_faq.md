# Payment FAQ
A payment can have pending, completed, failed, declined, or rejected status. A pending status means the payment has not reached a final state. A failed or declined status does not by itself establish fraud.

# Payment records
A transaction record contains the transaction identifier, amount, sender, receiver, status, and creation timestamp. The application should use authenticated user-scoped database queries when presenting transaction history.

# Disputes and unknown transactions
If a user does not recognize a transaction, advise them to contact their payment provider through its verified support channel. Do not claim that a transaction is fraudulent based only on an anomaly score.
