from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session
import os
import math
#--------------------------------------------
#for addagent
from flask import jsonify
from flask import request
from MySQLdb import IntegrityError
#-------------------------------------------

app = Flask(__name__, 
            template_folder=os.getcwd(), 
            static_url_path='',  
            static_folder=os.getcwd())

app.secret_key = 'your_secret_key'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'HetMak123$'  
app.config['MYSQL_DB'] = 'userdb'

mysql = MySQL(app)

# Route for the login page
@app.route('/index')
def index():
    return render_template('loginindex.html')

# Display the login form (GET request) and handle login form submission (POST request)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username = %s", [username])
        user = cur.fetchone()
        cur.close()

        if user and check_password_hash(user[2], password):
            session['username'] = user[1]  # store username in session

            flash('Login successful!', 'success')

            if user[1] == 'admin':  # Check if the user is 'admin'
                return redirect(url_for('admin_dashboard'))  # Redirect to admin dashboard
            else:
                return redirect(url_for('home'))  # Redirect to regular home page for non-admin users
        else:
            flash('Invalid credentials. Please try again.', 'danger')
            return redirect(url_for('login'))  # Redirect back to the login page on failure

    return render_template('loginindex.html')

# Handle signup
@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    hashed_password = generate_password_hash(password)

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE username = %s", [username])
    existing_user = cur.fetchone()

    if existing_user:
        flash('Username already exists. Please choose a different one.', 'danger')
        return redirect(url_for('index'))  # Stay on the page if registration fails

    cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (username, email, hashed_password))
    mysql.connection.commit()
    cur.close()

    flash('User registered successfully! Please log in.', 'success')
    return redirect(url_for('index'))  # Redirect to login after successful registration

@app.route('/')
def home():
    username = session.get('username')  # Retrieve the username from the session
    return render_template('index.html', username=username)

@app.route('/logout')
def logout():
    session.pop('username', None)  # Remove username from session
    flash('You have been logged out successfully!', 'success')
    return redirect(url_for('home'))

#list users
@app.route('/admin_users')
def admin_users():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users")
    users = cur.fetchall()
    cur.close()
    return render_template('admin_users.html', users=users)

#edit users
@app.route('/admin_users/<int:id>', methods=['GET', 'POST'])
def edit_user(id):
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        # Only update password if a new password is provided
        if password:
            hashed_password = generate_password_hash(password)
            cur.execute('''UPDATE users SET username = %s, email = %s, password = %s 
                           WHERE id = %s''', (username, email, hashed_password, id))
        else:
            cur.execute('''UPDATE users SET username = %s, email = %s 
                           WHERE id = %s''', (username, email, id))
        mysql.connection.commit()
        cur.close()
        
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin_users'))

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE id = %s", [id])
    user = cur.fetchone()
    cur.close()

    return jsonify(user)

#delete users
@app.route('/delete_user/<int:id>', methods=['POST'])
def delete_user(id):
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM users WHERE id = %s", [id])
        mysql.connection.commit()
        cur.close()
        flash('User deleted successfully!', 'success')
    except Exception as e:
        flash('An error occurred while deleting the user: {}'.format(e), 'error')

    return redirect(url_for('admin_users'))

# Route for admin dashboard
@app.route('/admin_dashboard', methods=['GET'])
def admin_dashboard():
    # Ensure only admin users can access the dashboard
    username = session.get('username')
    if username != 'admin':  # Assuming 'admin' is the admin username
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor()

    # Query for number of agents
    cursor.execute("SELECT COUNT(*) FROM agents")
    total_agents = cursor.fetchone()[0]

    # Query for number of users
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # Query for number of properties
    cursor.execute("SELECT COUNT(*) FROM properties")
    total_properties = cursor.fetchone()[0]

    # Query for revenue (assuming it’s based on property price or rent)
    cursor.execute("SELECT SUM(property_price) FROM properties WHERE property_status = 'Sale'")
    total_sales_revenue = cursor.fetchone()[0] or 0  # Handle if revenue is None

    cursor.execute("SELECT SUM(property_price) FROM properties WHERE property_status = 'Rent'")
    total_rent_revenue = cursor.fetchone()[0] or 0  # Handle if revenue is None

    # Fetch the last 5 properties by id
    cursor.execute('SELECT * FROM properties ORDER BY id DESC LIMIT 5')
    recent_properties = cursor.fetchall()

    # Fetch different types of properties
    cursor.execute('SELECT property_type, COUNT(*) as count FROM properties GROUP BY property_type')
    property_types = cursor.fetchall()

    cursor.close()

    # Render the admin dashboard template with the fetched data
    return render_template(
        'admin_dashboard.html',
        total_agents=total_agents,
        total_users=total_users,
        total_properties=total_properties,
        total_sales_revenue=total_sales_revenue,
        total_rent_revenue=total_rent_revenue,
        recent_properties=recent_properties,
        property_types=property_types,
        username=username  # To display the logged-in admin's name
    )

@app.route('/dashboard') # Probably not used
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html', username=session['username'])
    else:
        flash('Please log in first', 'warning')
        return redirect(url_for('index'))

@app.route('/property')
def property():
    username = session.get('username')  # Retrieve the username from session
    return render_template('property.html', username=username)

@app.route('/property_1')
def property_1():
    username = session.get('username')  # Retrieve the username from session
    return render_template('West_Brookdale_Avenue.html', username=username)

@app.route('/property_2')
def property_2():
    username = session.get('username')  # Retrieve the username from session
    return render_template('East_Haverford_Road.html', username=username)

@app.route('/property_3')
def property_3():
    username = session.get('username')  # Retrieve the username from session
    return render_template('South_Windmere_Lane.html', username=username)

@app.route('/property_4')
def property_4():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Old_Whitmore_Street.html', username=username)

@app.route('/property_5')
def property_5():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Maple_Crest_Boulevard.html', username=username)

@app.route('/property_6')
def property_6():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Riverstone_Drive.html', username=username)

@app.route('/property_7')
def property_7():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Hampton_Grove_Way.html', username=username)

@app.route('/property_8')
def property_8():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Elmwood_Park_Road.html', username=username)

@app.route('/property_9')
def property_9():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Hillcrest_View_Court.html', username=username)

@app.route('/property2')
def property2():
    username = session.get('username')  # Retrieve the username from session
    return render_template('property2.html', username=username)

@app.route('/property2_1')
def property2_1():
    username = session.get('username')  # Retrieve the username from session
    return render_template('East_Wellington_Avenue.html', username=username)

@app.route('/property2_2')
def property2_2():
    username = session.get('username')  # Retrieve the username from session
    return render_template('South_Briarwood_Lane.html', username=username)

@app.route('/property2_3')
def property2_3():
    username = session.get('username')  # Retrieve the username from session
    return render_template('North_Windmere_Lane.html', username=username)

@app.route('/property2_4')
def property2_4():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Birchwood_Place.html', username=username)

@app.route('/property2_5')
def property2_5():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Oakridge_Crescent.html', username=username)

@app.route('/property2_6')
def property2_6():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Harborstone_Street.html', username=username)

@app.route('/property2_7')
def property2_7():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Summit_Hill_Lane.html', username=username)

@app.route('/property2_8')
def property2_8():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Lakeview_Terrace_Boulevard.html', username=username)

@app.route('/property2_9')
def property2_9():
    username = session.get('username')  # Retrieve the username from session
    return render_template('Silverbrook_Drive.html', username=username)

@app.route('/propertysingle')
def propertysingle():
    username = session.get('username')  # Retrieve the username from session
    return render_template('property-single.html', username=username)

# Route for showing agents
# Combine the two functions into one to avoid overwriting
@app.route('/agents', defaults={'page': 1}, methods=['GET'])
@app.route('/agents/page/<int:page>', methods=['GET'])
def agents(page):
    username = session.get('username')
    per_page = 8
    offset = (page - 1) * per_page
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM agents")
    total_records = cursor.rowcount
    num_pages = math.ceil(total_records / per_page)
    cursor.execute("SELECT * FROM agents LIMIT %s OFFSET %s", (per_page, offset))
    agents = cursor.fetchall()
    cursor.close()

    return render_template('agents.html', agents=agents, username=username, page=page, num_pages=num_pages)

# List agents data
@app.route('/admin_agents', defaults={'page': 1})
@app.route('/admin_agents/page/<int:page>')
def admin_agents(page):
    per_page = 8
    offset = (page - 1) * per_page
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM agents LIMIT %s OFFSET %s", (per_page, offset))
    agents = cursor.fetchall()
    cursor.close()

    # To check if there are more agents for next page
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM agents")
    total_agents = cursor.fetchone()[0]
    has_next = (offset + per_page) < total_agents
    return render_template('admin_agents.html', agents=agents, page=page, has_next=has_next)

# Edit agents data
@app.route('/admin_agents/<int:agent_id>', methods=['GET'])
def get_agent_details(agent_id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT first_name, last_name, email, phone, salary, experience, res_address, agent_id FROM agents WHERE agent_id = %s", (agent_id,))
    agent = cursor.fetchone()
    cursor.close()

    if agent:
        # Return the agent details as JSON
        return jsonify({
            "1": agent[0],  # first_name
            "3": agent[1],  # last_name
            "5": agent[2],  # email
            "6": agent[3],  # phone
            "14": agent[4],  # salary
            "12": agent[5],  # experience
            "7": agent[6],  # res_address
            "10": agent[7]  # agent_id
        })
    else:
        return jsonify({"error": "Agent not found"}), 404

# Update agent data
@app.route('/update_agent', methods=['POST'])
def update_agent():
    agent_id = request.form['agent_id']
    
    # Fetch the existing agent details from the database
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT first_name, last_name, email, phone, salary, experience, res_address FROM agents WHERE agent_id = %s", (agent_id,))
    current_agent = cursor.fetchone()

    # Check for each field, use the current value if the new one is missing
    first_name = request.form['first_name'] or current_agent[0]
    last_name = request.form['last_name'] or current_agent[1]
    email = request.form['email'] or current_agent[2]
    phone = request.form['phone'] or current_agent[3]
    salary = request.form['salary'] or current_agent[4]
    experience = request.form['experience'] or current_agent[5]
    res_address = request.form['res_address'] or current_agent[6]

    # Update the agent with either the new or the current values
    cursor.execute("""
        UPDATE agents
        SET first_name = %s, last_name = %s, email = %s, phone = %s, salary = %s, experience = %s, res_address = %s
        WHERE agent_id = %s
    """, (first_name, last_name, email, phone, salary, experience, res_address, agent_id))
    mysql.connection.commit()
    cursor.close()

    flash('Agent updated successfully', 'success')
    return redirect(url_for('admin_agents'))

# Delete agent data 
@app.route('/delete_agent/<int:agent_id>', methods=['POST'])
def delete_agent(agent_id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM agents WHERE agent_id = %s", (agent_id,))
    mysql.connection.commit()
    cursor.close()

    flash('Agent deleted successfully', 'success')
    return redirect(url_for('admin_agents'))

#Property Enquiry form
@app.route('/express_interest', methods=['POST'])
def express_interest():
    if 'username' not in session:
        flash("You need to log in to express interest in a property.")
        return redirect(url_for('login'))
    
    property_id = request.args.get('property_id')
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    message = request.form.get('message', '')

    cursor = mysql.connection.cursor()
    # Insert the interest into the leads table in the database
    cursor.execute('INSERT INTO leads (property_id, user_name, email, phone, message) VALUES (%s, %s, %s, %s, %s)', 
               (property_id, name, email, phone, message))
    mysql.connection.commit()

    flash('Thank you for your interest! We will get in touch with you soon.', 'success')
    return redirect(url_for('property_details', property_id=property_id))

# Assign agent to a lead
@app.route('/assign_agent/<int:lead_id>', methods=['GET', 'POST'])
def assign_agent(lead_id):
    if request.method == 'POST':
        agent_id = request.form['agent_id']
        cursor = mysql.connection.cursor()
        cursor.execute('UPDATE leads SET agent_id = %s WHERE id = %s', (agent_id, lead_id))
        mysql.connection.commit()
        flash('Agent assigned successfully.', 'success')
        return redirect(url_for('admin_leads'))

    # Fetch available agents
    cursor = mysql.connection.cursor()
    cursor.execute('SELECT id, first_name, last_name FROM agents')
    agents = cursor.fetchall()
    
    # Check if lead is already assigned
    cursor.execute('SELECT agent_id FROM leads WHERE id = %s', (lead_id,))
    lead_assigned = cursor.fetchone()[0] is not None

    return render_template('assign_agent.html', lead_id=lead_id, agents=agents, lead_assigned=lead_assigned)

# Close leads
@app.route('/close_lead/<int:lead_id>')
def close_lead(lead_id):
    cursor = mysql.connection.cursor()
    cursor.execute('UPDATE leads SET status = "Closed" WHERE id = %s', (lead_id,))
    mysql.connection.commit()
    flash('Lead marked as closed.', 'success')
    return redirect(url_for('admin_leads'))

# Re-open Lead
@app.route('/reopen_lead/<int:lead_id>', methods=['POST'])
def reopen_lead(lead_id):
    cursor = mysql.connection.cursor()
    cursor.execute('UPDATE leads SET status = "Open" WHERE id = %s', (lead_id,))
    mysql.connection.commit()
    flash('Lead reopened successfully.', 'success')
    return redirect(url_for('admin_leads'))

# Modify admin leads
@app.route('/admin/leads')
def admin_leads():
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT leads.id, leads.property_id, leads.user_name, leads.email, leads.phone, 
               leads.message, leads.inquiry_date, leads.status,
               properties.property_name as property_name,
               agents.first_name, agents.last_name
        FROM leads
        LEFT JOIN properties ON leads.property_id = properties.id
        LEFT JOIN agents ON leads.agent_id = agents.id           
    """)
    leads = cursor.fetchall()
    return render_template('leads.html', leads=leads)

@app.route('/about')
def about():
    username = session.get('username')  # Retrieve the username from session
    return render_template('about.html', username=username)

@app.route('/contact')
def contact():
    username = session.get('username')  # Retrieve the username from session
    return render_template('contact.html', username=username)

# Route for showing properties with pagination and search functionality
@app.route('/properties', defaults={'page': 1}, methods=['GET'])
@app.route('/properties/page/<int:page>', methods=['GET'])
def properties(page):
    username = session.get('username')  # For session-based authentication (if applicable)
    per_page = 9  # Number of properties to display per page
    offset = (page - 1) * per_page
   
    property_type = request.args.get('property_type')  # Assumes name="property_type" in form
    property_status = request.args.get('property_status')  # Assumes name="property_status"
    min_beds = request.args.get('min_beds')  # Assumes name="min_beds"
    min_bathrooms = request.args.get('min_bathrooms')  # Assumes name="min_bathrooms"
    price_range = request.args.get('price_range')  # Assumes name="price_range"
    min_area = request.args.get('min_area')  # Assumes name="min_area"
    
    cursor = mysql.connection.cursor()

    # Base query for retrieving properties
    query = "SELECT * FROM properties WHERE 1=1"
    params = []

    # Add filters to query if they are not empty
    if property_type and property_type != 'Type':
        query += " AND property_type = %s"
        params.append(property_type)
    if property_status and property_status != 'Type':
        query += " AND property_status = %s"
        params.append(property_status)
    if min_beds:
        query += " AND beds >= %s"
        params.append(min_beds)
    if min_bathrooms:
        query += " AND baths >= %s"
        params.append(min_bathrooms)
    if price_range:
        price_range_values = price_range.split('-')
        query += " AND property_price BETWEEN %s AND %s"
        params.append(price_range_values[0].strip('$').replace(',', '').strip())
        params.append(price_range_values[1].strip('$').replace(',', '').strip())
    if min_area:
        query += " AND property_area >= %s"
        params.append(min_area)

    # Count total filtered records
    cursor.execute(query, params)
    total_records = cursor.rowcount

    # Add pagination to the query
    query += " LIMIT %s OFFSET %s"
    params.extend([per_page, offset])

    # Fetch the filtered properties for the current page
    cursor.execute(query, params)
    properties = cursor.fetchall()
    cursor.close()

    num_pages = math.ceil(total_records / per_page)

    # Pass the search parameters back to the template to preserve them in the search form
    return render_template('properties.html', properties=properties, username=username, page=page, num_pages=num_pages, property_type=property_type, property_status=property_status, min_bed=min_beds, min_bathrooms=min_bathrooms, price_range=price_range, min_area=min_area )

# Route for individual property details
@app.route('/property/<int:property_id>', methods=['GET'])
def property_details(property_id):
    username = session.get('username')
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM properties WHERE id = %s", (property_id,))
    property = cursor.fetchone()
    cursor.close()

    if not property:
        flash('Property not found', 'error')
        return redirect(url_for('properties'))

    return render_template('property_details.html', property=property, username=username)

# Fetch property by ID for editing
@app.route('/admin_properties/<int:id>', methods=['GET'])
def get_property(id):
    cursor = mysql.connection.cursor()
    
    # Fetch only the relevant fields needed for editing
    cursor.execute("SELECT id, property_name, address, property_price FROM properties WHERE id = %s", (id,))
    property_data = cursor.fetchone()
    
    # Return the fetched data as a structured JSON response
    if property_data:
        property_response = {
            'id': property_data[0],
            'property_name': property_data[1],
            'address': property_data[2],
            'property_price': property_data[3]
        }
        return jsonify(property_response)
    else:
        return jsonify({'error': 'Property not found'}), 404

# List admin properties
@app.route('/admin_properties')
def admin_properties():
    # Pagination setup
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page

    # Fetch properties from database
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM properties LIMIT %s OFFSET %s", (per_page, offset))
    properties = cursor.fetchall()
    cursor.close()

    # Check if there's a next page
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM properties")
    total_properties = cursor.fetchone()[0]
    has_next = total_properties > page * per_page

    return render_template('admin_property.html', properties=properties, page=page, has_next=has_next)

# Update a property
@app.route('/update_property', methods=['POST'])
def update_property():
    id = request.form['id']
    property_name = request.form['property_name']
    address = request.form['address']
    property_price = request.form['property_price']

    cursor = mysql.connection.cursor()
    cursor.execute("""
        UPDATE properties SET property_name=%s, address=%s, property_price=%s WHERE id=%s
    """, (property_name, address, property_price, id))
    mysql.connection.commit()
    cursor.close()

    return redirect(url_for('admin_properties'))

# Delete a property
@app.route('/delete_property/<int:id>', methods=['POST'])
def delete_property(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM properties WHERE id = %s", (id,))
    mysql.connection.commit()
    cursor.close()

    return redirect(url_for('admin_properties'))

# Route for adding a new agent
@app.route('/admin_add_agent', methods=['GET', 'POST'])
def add_agent():
    if request.method == 'POST':
        # Get form data
        first_name = request.form['firstName']
        middle_name = request.form.get('middleName', '')  # Optional
        last_name = request.form['lastName']
        dob = request.form['dob']
        email = request.form['email']
        phone = request.form['phone']
        res_address = request.form['resAddress']
        nationality = request.form['nationality']
        agent_id = request.form['agentId']
        date_of_joining = request.form['dateOfJoining']
        experience = request.form['experience']
        specialization = request.form['specialization']
        salary = request.form['salary']
        
        # Debugging: Print all form data
        print(f"First Name: {first_name}, Last Name: {last_name}, Email: {email}, Phone: {phone}")
        print(f"Agent ID: {agent_id}, Date of Joining: {date_of_joining}, Specialization: {specialization}")
        
        # Handle file uploads if necessary (for profile photo and ID proof)
        profile_photo = request.files['media-input']
        id_proof = request.files['media-input1']

        upload_folder = 'uploads/'
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)

        # Handle file uploads (for profile photo and ID proof)
        profile_photo_filename = None
        id_proof_filename = None

        if profile_photo:
            profile_photo_filename = profile_photo.filename
            profile_photo.save(os.path.join(upload_folder, profile_photo_filename))

        if id_proof:
            id_proof_filename = id_proof.filename
            id_proof.save(os.path.join(upload_folder, id_proof_filename))

        # Insert into MySQL database
        try:
            cursor = mysql.connection.cursor()
            cursor.execute('''INSERT INTO agents (first_name, middle_name, last_name, dob, email, phone, res_address, 
                              nationality, profile_photo, agent_id, date_of_joining, experience, specialization, salary, id_proof) 
                              VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''', 
                           (first_name, middle_name, last_name, dob, email, phone, res_address, nationality, 
                            profile_photo_filename, agent_id, date_of_joining, experience, specialization, salary, id_proof_filename))
            mysql.connection.commit()
            cursor.close()

            flash('Agent added successfully!', 'success')
        except IntegrityError:
            flash('Agent already exists. Please check the agent ID or email.', 'error')
        except Exception as e:
            flash('An error occurred while adding the agent.', 'error')

        
        return redirect(url_for('add_agent'))
    return render_template('add_agent.html')
#----------------------------------

#---------------------------------
#for property

@app.route('/admin_add_property', methods=['GET', 'POST'])
def add_property():
    if request.method == 'POST':
        # Get form data
        property_name = request.form['property-name']
        property_area = request.form['property-area']
        property_type = request.form['property-type']
        property_status = request.form['property-status']
        property_price = request.form['property-price']
        max_rooms = request.form['max-rooms']
        beds = request.form['beds']
        baths = request.form['baths']
        description = request.form['description']
        address = request.form['address']
        zip_code = request.form['zip-code']

         # Handle multiple media uploads
        media_files = request.files.getlist('media-input')  # Multiple files
        media_filenames = []
        if media_files:
            for media in media_files:
                if media.filename:
                    media_filename = media.filename
                    media.save(os.path.join('uploads', media_filename))
                    media_filenames.append(media_filename)

        # Join filenames with a comma to store them as a single string
        media_filenames_str = ','.join(media_filenames) if media_filenames else None
        
        video = request.files['media-input1']
        video_filename = None
        if video:
            video_filename = video.filename
            video.save(os.path.join('uploads', video_filename))

        # Handle additional features (if not checked, set as False/0)
        features = request.form.getlist('features')
        emergency_exit = 1 if 'emergency-exit' in features else 0
        cctv = 1 if 'cctv' in features else 0
        free_wifi = 1 if 'free-wifi' in features else 0
        air_conditioning = 1 if 'air-conditioning' in features else 0
        terrace = 1 if 'terrace' in features else 0
        laundry_service = 1 if 'laundry-service' in features else 0
        balcony = 1 if 'balcony' in features else 0

        # Insert into MySQL database
        try:
            cursor = mysql.connection.cursor()
            # Ensure number of placeholders match values
            cursor.execute('''
                INSERT INTO properties (property_name, property_area, property_type, property_status, property_price, max_rooms, beds, baths, 
                media, video_link, description, address, zip_code, emergency_exit, cctv, free_wifi, air_conditioning, 
                terrace, laundry_service, balcony) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (property_name, property_area, property_type, property_status, property_price, max_rooms, beds, baths, media_filenames_str, video_filename,
                  description, address, zip_code, emergency_exit, cctv, free_wifi, air_conditioning, terrace,
                  laundry_service, balcony))
            mysql.connection.commit()
            cursor.close()

            flash('Property added successfully!', 'success')
        except IntegrityError:
            flash('Integrity error: This property already exists or conflicts with another record.', 'error')
        except Exception as e:
            flash('An error occurred while adding the property: {}'.format(e), 'error')
        
        return redirect(url_for('add_property'))

    return render_template('propertyform.html')
#-----------------

if __name__ == '__main__':
    app.run(debug=True)
