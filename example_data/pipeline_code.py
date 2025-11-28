# Extract customers table from OLTP
def extract_customers(db):
    """
    Pulls customers incrementally using updated_at watermark.
    """
    pass


# Load and aggregate order metrics
def transform_orders(df):
    """
    - Filter cancelled orders
    - Aggregate order totals
    """
    pass