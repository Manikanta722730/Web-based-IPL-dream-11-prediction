import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
from flask import request, session
import pandas as pd

def init_db():
    """Initialize the database and create tables if they don't exist."""
    db_path = 'users.db'
    
    # Create database if it doesn't exist
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create teams table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS teams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_name TEXT UNIQUE NOT NULL
    )
    ''')
    
    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create match_selections table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS match_selections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        team1_id INTEGER,
        team2_id INTEGER,
        venue TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(team1_id) REFERENCES teams(id),
        FOREIGN KEY(team2_id) REFERENCES teams(id)
    )
    ''')
    
    # Create selected_players table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS selected_players (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_selection_id INTEGER,
        team_number INTEGER,
        player_name TEXT,
        FOREIGN KEY(match_selection_id) REFERENCES match_selections(id)
    )
    ''')
    
    # Insert default teams if they don't exist
    default_teams = ['SRH', 'PBKS', 'CSK', 'KKR', 'DC', 'RCB', 'MI', 'RR', 'GT', 'LSG']
    for team in default_teams:
        cursor.execute('INSERT OR IGNORE INTO teams (team_name) VALUES (?)', (team,))
    
    conn.commit()
    conn.close()

def add_user(email, password):
    """Add a new user to the database."""
    try:
        db_path = os.path.abspath('users.db')
        print("Adding user to:", db_path)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Hash the password before storing
        hashed_password = generate_password_hash(password)
        
        cursor.execute('INSERT INTO users (email, password) VALUES (?, ?)',
                      (email, hashed_password))
        
        conn.commit()
        conn.close()
        print("User added successfully.")
        return True
    except sqlite3.IntegrityError:
        # Email already exists
        print("Email already exists.")
        return False
    except Exception as e:
        print(f"Error adding user: {e}")
        return False

def verify_user(email, password):
    """Verify user credentials."""
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT password FROM users WHERE email = ?', (email,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result and check_password_hash(result[0], password):
            return True
        return False
    except Exception as e:
        print(f"Error verifying user: {e}")
        return False

def get_user_by_email(email):
    """Get user details by email."""
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, email, created_at FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        conn.close()
        
        if user:
            return {
                'id': user[0],
                'email': user[1],
                'created_at': user[2]
            }
        return None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

def get_team_id(team_name):
    """Get team ID from team name."""
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM teams WHERE team_name = ?', (team_name,))
        team_id = cursor.fetchone()
        
        conn.close()
        
        return team_id[0] if team_id else None
    except Exception as e:
        print(f"Error getting team ID: {e}")
        return None

def insert_match_selection(user_id, team1, team2, players1, players2, venue):
    try:
        db_path = os.path.abspath('users.db')
        print("Inserting match selection to:", db_path)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get team IDs
        team1_id = get_team_id(team1)
        team2_id = get_team_id(team2)
        
        if not team1_id or not team2_id:
            raise Exception("Invalid team names")
        
        # Insert match selection
        cursor.execute('''
            INSERT INTO match_selections (user_id, team1_id, team2_id, venue)
            VALUES (?, ?, ?, ?)
        ''', (user_id, team1_id, team2_id, venue))
        
        match_selection_id = cursor.lastrowid
        
        # Insert players for team 1
        for player in players1:
            cursor.execute('''
                INSERT INTO selected_players (match_selection_id, team_number, player_name)
                VALUES (?, ?, ?)
            ''', (match_selection_id, 1, player))
        
        # Insert players for team 2
        for player in players2:
            cursor.execute('''
                INSERT INTO selected_players (match_selection_id, team_number, player_name)
                VALUES (?, ?, ?)
            ''', (match_selection_id, 2, player))
        
        conn.commit()
        conn.close()
        print("Match selection inserted successfully.")
        return True
    except Exception as e:
        print(f"Error inserting match selection: {e}")
        return False

def get_squad(team_name):
    if team_name == 'SRH':
        return srh_fp
    elif team_name == 'PBKS':
        return pbks_fp
    elif team_name == 'CSK':
        return csk_fp
    elif team_name == 'KKR':
        return kkr_fp
    elif team_name == 'DC':
        return dc_fp
    elif team_name == 'RCB':
        return rcb_fp
    elif team_name == 'MI':
        return mi_fp
    elif team_name == 'RR':
        return rr_fp
    elif team_name == 'GT':
        return gt_fp
    elif team_name == 'LSG':
        return lsg_fp
    else:
        return {}

def get_leaderboard(limit=10):
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.email, m.team1, m.team2, m.players1, m.players2, m.venue, m.created_at
            FROM match_selections m
            JOIN users u ON m.user_id = u.id
            ORDER BY m.created_at DESC
            LIMIT ?
        ''', (limit,))
        leaderboard = cursor.fetchall()
        conn.close()
        return leaderboard
    except Exception as e:
        print(f"Error fetching leaderboard: {e}")
        return [] 