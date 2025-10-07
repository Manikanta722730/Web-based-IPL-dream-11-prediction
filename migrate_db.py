import sqlite3
import os

def migrate_database():
    """Migrate data from old schema to new normalized schema."""
    if not os.path.exists('users.db'):
        print("No existing database found. Skipping migration.")
        return

    # Create a backup of the existing database
    if os.path.exists('users.db'):
        os.rename('users.db', 'users.db.backup')

    # Connect to the backup database
    conn_old = sqlite3.connect('users.db.backup')
    cursor_old = conn_old.cursor()

    # Create new database with new schema
    from database import init_db
    init_db()

    # Connect to new database
    conn_new = sqlite3.connect('users.db')
    cursor_new = conn_new.cursor()

    try:
        # Migrate users
        cursor_old.execute('SELECT id, email, password, created_at FROM users')
        users = cursor_old.fetchall()
        for user in users:
            cursor_new.execute('''
                INSERT INTO users (id, email, password, created_at)
                VALUES (?, ?, ?, ?)
            ''', user)

        # Migrate match selections
        cursor_old.execute('SELECT id, user_id, team1, team2, players1, players2, venue, created_at FROM match_selections')
        matches = cursor_old.fetchall()
        
        for match in matches:
            # Get team IDs
            cursor_new.execute('SELECT id FROM teams WHERE team_name = ?', (match[2],))
            team1_id = cursor_new.fetchone()[0]
            
            cursor_new.execute('SELECT id FROM teams WHERE team_name = ?', (match[3],))
            team2_id = cursor_new.fetchone()[0]

            # Insert match selection
            cursor_new.execute('''
                INSERT INTO match_selections (id, user_id, team1_id, team2_id, venue, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (match[0], match[1], team1_id, team2_id, match[6], match[7]))

            # Insert players for team 1
            players1 = match[4].split(',')
            for player in players1:
                cursor_new.execute('''
                    INSERT INTO selected_players (match_selection_id, team_number, player_name)
                    VALUES (?, ?, ?)
                ''', (match[0], 1, player.strip()))

            # Insert players for team 2
            players2 = match[5].split(',')
            for player in players2:
                cursor_new.execute('''
                    INSERT INTO selected_players (match_selection_id, team_number, player_name)
                    VALUES (?, ?, ?)
                ''', (match[0], 2, player.strip()))

        conn_new.commit()
        print("Migration completed successfully!")

    except Exception as e:
        print(f"Error during migration: {e}")
        # Restore backup if migration fails
        conn_new.close()
        os.remove('users.db')
        os.rename('users.db.backup', 'users.db')
        print("Migration failed. Original database restored.")
    finally:
        conn_old.close()
        conn_new.close()

if __name__ == '__main__':
    migrate_database() 