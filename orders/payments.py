
import random

def process_payment(order, payment_details):
    """
    Dummy payment processing function.
    In a real application, this would interact with a payment gateway.
    """
    return True, "payment always successful"
    # if random.choice([True, False]):
    #     return True, "Payment successful"
    # else:
    #     return False, "Payment failed"
