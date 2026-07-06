from app import app
from seed_data import (
    seed_users,seed_staff,seed_treks,seed_bookings
)



def run_seed():
    with app.app_context():
        seed_users(),
        seed_staff(),
        seed_treks(),
        seed_bookings()
    print("ALL SEED DATA INSERTED")

if __name__ == "__main__":
    run_seed()
