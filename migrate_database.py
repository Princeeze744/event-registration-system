from app import app, db
from database import Registrant

def migrate_database():
    with app.app_context():
        # Check if the checkin_status column exists
        try:
            # This will fail if the column doesn't exist
            test_query = Registrant.query.filter_by(checkin_status=False).first()
            print("Database already has the new columns.")
        except Exception as e:
            if "no such column: registrant.checkin_status" in str(e):
                print("Adding new columns to database...")
                
                # Use raw SQL to alter the table
                from sqlalchemy import text
                
                # Add checkin_status column
                db.session.execute(text('''
                    ALTER TABLE registrant ADD COLUMN checkin_status BOOLEAN DEFAULT FALSE
                '''))
                
                # Add checkin_time column
                db.session.execute(text('''
                    ALTER TABLE registrant ADD COLUMN checkin_time DATETIME
                '''))
                
                db.session.commit()
                print("Database migration completed successfully!")
            else:
                print(f"Unexpected error: {e}")

if __name__ == '__main__':
    migrate_database()