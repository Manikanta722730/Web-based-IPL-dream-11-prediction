from flask import Flask, request, render_template,redirect,url_for, flash, session
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from database import init_db, add_user, verify_user, get_user_by_email, insert_match_selection

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for session management

# Initialize database
init_db()

Team_1=  []
Team_2 = []
Team1_Squad = {}
Team2_Squad = {}

# Importing basic libraries
# Reading files
byb=pd.read_csv('IPl Ball-by-Ball 2008-2023.csv')
match= pd.read_csv('IPL Mathces 2008-2023.csv')
byb.head()

# Fantasy Points

Batsman_points = {'Run':1, 'bFour':1, 'bSix':2, '30Runs':4,
        'Half_century':8, 'Century':16, 'Duck':-2, '170sr':6,
                 '150sr':4, '130sr':2, '70sr':-2, '60sr':-4, '50sr':-6}

Bowling_points = {'Wicket':25, 'LBW_Bowled':8, '3W':4, '4W':8, 
                  '5W':16, 'Maiden':12, '5rpo':6, '6rpo':4, '7rpo':2, '10rpo':-2,
                 '11rpo':-4, '12rpo':-6}

Fielding_points = {'Catch':8, '3Cath':4, 'Stumping':12, 'RunOutD':12,
                  'RunOutInd':6}

def calculate_player_fantasy_points(player_name):
    """Calculate fantasy points for a player based on historical performance."""
    try:
        # Get all matches for the player
        player_matches = byb[byb['batsman'] == player_name]['id'].unique()
        if len(player_matches) == 0:
            return 111  # Default value if no data found
            
        total_points = 0
        matches_played = len(player_matches)
        
        # Calculate batting points
        for match_id in player_matches:
            match_data = byb[byb['id'] == match_id]
            player_data = match_data[match_data['batsman'] == player_name]
            
            runs = sum(player_data['batsman_runs'])
            fours = len(player_data[player_data['batsman_runs'] == 4])
            sixes = len(player_data[player_data['batsman_runs'] == 6])
            
            # Basic batting points
            total_points += runs + (fours * Batsman_points['bFour']) + (sixes * Batsman_points['bSix'])
            
            # Milestone points
            if runs >= 100:
                total_points += Batsman_points['Century']
            elif runs >= 50:
                total_points += Batsman_points['Half_century']
            elif runs >= 30:
                total_points += Batsman_points['30Runs']
            elif runs == 0:
                total_points += Batsman_points['Duck']
        
        # Calculate bowling points
        for match_id in player_matches:
            match_data = byb[byb['id'] == match_id]
            player_data = match_data[match_data['bowler'] == player_name]
            
            wickets = sum(player_data['is_wicket'])
            if wickets >= 5:
                total_points += Bowling_points['5W']
            elif wickets >= 4:
                total_points += Bowling_points['4W']
            elif wickets >= 3:
                total_points += Bowling_points['3W']
            
            # Add points for wickets
            total_points += wickets * Bowling_points['Wicket']
            
            # Add points for LBW and bowled
            lbw_bowled = len(player_data[player_data['dismissal_kind'].isin(['lbw', 'bowled'])])
            total_points += lbw_bowled * Bowling_points['LBW_Bowled']
        
        # Calculate fielding points
        for match_id in player_matches:
            match_data = byb[byb['id'] == match_id]
            catches = len(match_data[(match_data['fielder'] == player_name) & 
                                   (match_data['dismissal_kind'] == 'caught')])
            run_outs = len(match_data[(match_data['fielder'] == player_name) & 
                                    (match_data['dismissal_kind'] == 'run out')])
            
            total_points += catches * Fielding_points['Catch']
            total_points += run_outs * Fielding_points['RunOutInd']
        
        # Calculate average points per match
        avg_points = total_points / matches_played
        return round(avg_points, 2)
        
    except Exception as e:
        print(f"Error calculating fantasy points for {player_name}: {e}")
        return 111  # Default value in case of error

def get_team_fantasy_points(team_players):
    """Get fantasy points for all players in a team."""
    return {player: calculate_player_fantasy_points(player) for player in team_players}

# Storing team players
# Here I have to do manual work... choosing the players after the toss and putting them here

#TEAM 1
srh = ['Abdul Samad','HC Brook','AK Markram','H Klaasen','RA Tripathi',
              'B Kumar', 'T Natarajan','Washington Sundar','M Jansen','Kartik Tyagi','Umran Malik']


#TEAM 2
pbks = ['S Dhawan', 'MA Agarwal', 'Arshdeep Singh','LS Livingstone','K Rabada','Jitesh Sharma',
          'SM Curran','Bhanuka Rajapakse','RD Chahar','Harpreet Brar', 'M Shahrukh Khan']


#TEAM 3
csk = ['MS Dhoni', 'Matheesha Pathirana', 'Shivam Dube','RD Gaikwad','AT Rayudu', 'MM Ali' ,'RA Jadeja','AM Rahane','Devon Conway', 'DL Chahar','MJ Santner']


#TEAM 4
kkr = ['N Rana','AD Russell', 'UT Yadav', 'SP Narine','Rahmanullah Gurbaz', 
       'SN Thakur', 'RK Singh', 'LH Ferguson', 'KL Nagarkoti','VR Iyer', 'Varun Chakravarthy']

#TEAM 5
dc = ['DA Warner', 'A Nortje','AR Patel', 'C Sakariya', 'KL Nagarkoti', 'Kuldeep Yadav', 'Lalit Yadav', 'L Ngidi', 'MR Marsh', 'Mustafizur Rahman','PP Shaw']


#TEAM 6
rcb= ['V Kohli' , 'GJ Maxwell' ,  'Mohammed Siraj',  'JR Hazlewood' ,'RM Patidar' , 'Anuj Rawat' , 'Shahbaz Ahmed',  'KD Karthik' ,'KV Sharma' , 'Wanindu Hasaranga' ,  'HV Patel' ]

              
#TEAM 7
mi = [ 'Ishan Kishan' , 'RG Sharma' ,  'SA Yadav',  'JJ Bumrah' ,'Akash Madhwal' , 'Tilak Varma' ,  'C Green',  'TH David' ,'PP Chawla' , 'K Kartikeya' , 'JP Behrendorff']


#TEAM 8
rr = ['SV Samson', 'JC Buttler', 'YBK Jaiswal', 'TA Boult', 'R Parag', 'SO Hetmyer', 'R Ashwin', 'M Prasidh Krishna', 'YS Chahal', 'D Padikkal', 'OC McCoy']


#TEAM 9
gt = [ 'HH Pandya', 'Rashid Khan', 'Shubman Gill', 'AS Joseph',  'R Tewatia','Mohammed Shami', 'WP Saha', 'Yash Dayal', 'DA Miller', 'B Sai Sudharsan','V Shankar']



#TEAM 10

lsg = ['KL Rahul', 'KH Pandya', 'MP Stoinis', 'N Pooran', 'MA Wood',  'Q de Kock', 'Ravi Bishnoi' , 'Avesh Khan', 'A Badoni' , 'DJ Hooda', 'A Mishra' ]


def get_players(team1,team2,team1_fp):
    fantasy_team_players = []

    for i in range(len(team1)):
        unq_ids = byb[byb["batsman"]==team1[i]]['id'].unique()
        mathces_played = len(unq_ids)
#         print ( "Number of matches played" , len(unq_ids),team1[i])
        bbr = []
        for x in unq_ids:
            bat_run = sum(byb[(byb["batsman"]==team1[i])&(byb['id']==x)]['batsman_runs'])
            bbr.append(bat_run)

        r30,r50,r100 =0,0,0
        for m in bbr:
            if m>=100:
                r100+=1
            elif m>=50:
                r50+=1
            elif m>=30:
                r30+=1
        try:
            catches = len(byb[(byb['fielder']==team1[i]) & (byb['dismissal_kind']=='caught')])/mathces_played
            run_outs = len(byb[(byb['fielder']==team1[i]) & (byb['dismissal_kind']=='run out')])/mathces_played
            extra_points = r30/mathces_played*Batsman_points['30Runs'] +r50/mathces_played*Batsman_points['Half_century'] +r100/mathces_played*Batsman_points['Century'] +catches*Fielding_points['Catch']+run_outs*Fielding_points['RunOutInd']
        except:
            catches, run_outs, extra_points = 0,0,0
        
        # Extra Points for bowlers to be estimated here
        wickets_taken = []
        for x in unq_ids:
            twx = sum(byb[(byb["bowler"]==team1[i]) & (byb['id']==x)]['is_wicket'])
            wickets_taken.append(twx)

        w3,w4,w5 = 0,0,0
        for z in wickets_taken:
            if z>=5:
                w5+=1
            elif z>=4:
                w4+=1
            elif z>=3:
                w3+=1
        try:
            lbws = len((byb[(byb['bowler']==team1[i]) & (byb['dismissal_kind']=='lbw')]))/mathces_played      
            bowled = len((byb[(byb['bowler']==team1[i]) & (byb['dismissal_kind']=='bowled')]))/mathces_played      
            wexp = w3/mathces_played*Bowling_points['3W'] + w4/mathces_played*Bowling_points['4W'] + w5/mathces_played*Bowling_points['5W'] + lbws*Bowling_points['LBW_Bowled'] + bowled*Bowling_points['LBW_Bowled']
        except:
            lbws, bowled, wexp = 0,0,0
        
        ffp = []
        for j in range(len(team2)):
            bat_vs_bowl = byb[(byb["batsman"]==team1[i]) & (byb["bowler"]==team2[j])]
            bowls_played = len(bat_vs_bowl.batsman_runs)
            runs_scored = sum(bat_vs_bowl.batsman_runs)
            fours = len(bat_vs_bowl[bat_vs_bowl['batsman_runs']==4])
            sixes = len(bat_vs_bowl[bat_vs_bowl['batsman_runs']==6])
            wicket = sum(bat_vs_bowl.is_wicket)
            if bowls_played <=6*10 and wicket >=5:
                penalty = -16
                print (team1[i], "ka wicket taken",wicket,"times by", team2[j])
            elif bowls_played <=6*8 and wicket >=4:
                penalty = -8
                print (team1[i], "ka wicket taken",wicket,"times by", team2[j])
            elif bowls_played <=6*6 and wicket >=3:
                penalty = -4
                print (team1[i], "'s wicket taken",wicket,"times by", team2[j])
            else:
                penalty = 0

            try:    
                strike_rate = int(runs_scored/bowls_played*100)
            except: 
                strike_rate = 'NA'            
            if bowls_played >=10 and strike_rate!='NA':
                if strike_rate >=170:
                    print (team1[i] ,"beaten", team2[j], "Runs", runs_scored,"bowls",bowls_played,"strike rate", strike_rate,'Out',wicket,'times', "Fours", fours,"Sixes", sixes)            
                elif strike_rate >=150:
                    print (team1[i] ,"beaten", team2[j], "Runs", runs_scored,"bowls",bowls_played,"strike rate", strike_rate,'Out',wicket,'times', "Fours", fours,"Sixes", sixes)            
   
            bowl_vs_bat = byb[(byb["bowler"]==team1[i]) & (byb["batsman"]==team2[j])]
            wicket_took = sum(bowl_vs_bat.is_wicket)
            fantasy_points1 = runs_scored + fours*Batsman_points['bFour'] + sixes*Batsman_points['bSix'] - wicket*Bowling_points['Wicket'] + wicket_took*Bowling_points['Wicket'] + penalty 
            ffp.append(fantasy_points1)
            print (team1[i] ,"against", team2[j], "Runs", runs_scored, 
                     "bowls",bowls_played,"strike rate", strike_rate,
                     'Out',wicket,'times', "Fours", fours,"Sixes", sixes, "fatansy points",fantasy_points1)
        sum_ffp = sum(ffp)
        if team1_fp[team1[i]] > 0:
            recent_performace_points = np.log(team1_fp[team1[i]])
        elif team1_fp[team1[i]] <0:
            recent_performace_points = -np.log(abs(team1_fp[team1[i]]))
        else:
            recent_performace_points = 0
        # Trying a new method for recent performancec point
        recent_performace_points = team1_fp[team1[i]]/3
        weight1 = 0.5
        weight2 = 1 - weight1
        final_fantasy_point = (sum_ffp + extra_points + wexp)*weight1 + recent_performace_points*weight2
        final_fantasy_point = round(final_fantasy_point,2)
        fantasy_team_players.append((final_fantasy_point,team1[i]))
        fantasy_team_players.sort(reverse=True)
#         print ("Fatasy points of",team1[i],final_fantasy_point)
    return fantasy_team_players

'''
def selection1():
    players_df = pd.read_excel('{Team_1}.xlsx')
    players = players_df['player_name'].tolist()
    selected_players = request.form.getlist('player')
    # Ensure exactly 11 players are selected
    if len(selected_players) == 11:
        # Store selected players in the Team list
        Team_1 = selected_players

def selection2(Team_2):
    players_df = pd.read_excel('{Team_2}.xlsx')
    players = players_df['player_name'].tolist()
'''

@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/signup', methods=['POST'])
def signup():
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    
    if password != confirm_password:
        flash('Passwords do not match!', 'error')
        return redirect(url_for('home'))
    
    if add_user(email, password):
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('home'))
    else:
        flash('Email already exists!', 'error')
        return redirect(url_for('home'))

@app.route('/process_login', methods=['POST'])
def process_login():
    email = request.form.get('email')
    password = request.form.get('password')
    
    if verify_user(email, password):
        user = get_user_by_email(email)
        session['user'] = user
        return redirect(url_for('index'))
    
    flash('Invalid email or password!', 'error')
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))

@app.route('/index', methods=['GET', 'POST'], endpoint='index')
def select_team():
    global Team_1, Team_2, Team1_Squad, Team2_Squad, user_choice1, user_choice2
    if request.method == 'POST':
        if 'team1' in request.form:
            user_choice1 = request.form['team1']
        else:
            error_message = 'Please select a team for Team 1.'
            print(error_message)
        if 'team2' in request.form:
            user_choice2 = request.form['team2']
        else:
            error_message = 'Please select a team for Team 2.'
            print(error_message)
        # Get venue
        venue = request.form.get('venue', '')
        p1 = f'Teams\{user_choice1}.xlsx'
        p1_df = pd.read_excel(p1)
        players1 = p1_df['player_name'].tolist()

        p2 = f'Teams\{user_choice2}.xlsx'
        p2_df = pd.read_excel(p2)
        players2 = p2_df['player_name'].tolist()

        # Calculate fantasy points dynamically
        Team1_Squad = get_team_fantasy_points(players1)
        Team2_Squad = get_team_fantasy_points(players2)

        selected_players1 = request.form.getlist('player1')
        selected_players2 = request.form.getlist('player2')
        print(selected_players1)
        print(selected_players2)

        if len(selected_players1) == 11 and len(selected_players2) == 11:
            Team_1 = selected_players1
            Team_2 = selected_players2
            # Save to database
            user_id = None
            if 'user' in session:
                user_id = session['user']['id']
            insert_match_selection(user_id, user_choice1, user_choice2, Team_1, Team_2, venue)
        else:
            error_message = 'Please select exactly 11 players for both teams.'
            return render_template('player.html', players1=players1, players2=players2, error_message=error_message)

        t1 = get_players(Team_1, Team_2, Team1_Squad)
        t2 = get_players(Team_2, Team_1, Team2_Squad)

        t3 = t1 + t2
        t3.sort(reverse=True)
        Team = pd.DataFrame(t3, columns=["Points", "Player"])
        Result = Team.iloc[:11].reset_index(drop=True)  # Get top 11 players, drop old index
        Result.index = Result.index + 1  # Start Sr from 1
        Result.columns = ["Points", "Player"]
        predicted_team = Result.to_html(index=True)  # Do not show pandas index

        return render_template('result.html', predicted_team=predicted_team)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
