from pyfingerprint.pyfingerprint import PyFingerprint
import sqlite3
import time

# Connect to fingerprint sensor
def connect_sensor():
    try:
        f = PyFingerprint('/dev/ttyUSB0', 57600, 0xFFFFFFFF, 0x00000000)
        if not f.verifyPassword():
            raise ValueError('Wrong fingerprint sensor password!')
    except Exception as e:
        print('Sensor connection failed:', str(e))
        exit(1)
    return f

# SQLite DB connection
def get_db():
    return sqlite3.connect('gatepass.db')

# Enroll a new fingerprint/user
def enroll_user(name):
    f = connect_sensor()
    print('Waiting for finger...')
    while not f.readImage():
        pass
    f.convertImage(0x01)
    result = f.searchTemplate()
    position = result[0]
    if position >= 0:
        print('Fingerprint already exists at position', position)
        return
    print('Remove finger...')
    time.sleep(2)
    print('Place same finger again...')
    while not f.readImage():
        pass
    f.convertImage(0x02)
    if f.compareCharacteristics() == 0:
        print('Fingerprints do not match!')
        return
    position = f.storeTemplate()
    print('Stored at position', position)
    # Store user in DB
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO users (name, finger_id) VALUES (?, ?)", (name, position))
    db.commit()
    db.close()
    print('User enrolled successfully!')

# Authenticate user and log entry/exit
def authenticate_and_log(action):
    f = connect_sensor()
    print('Waiting for finger...')
    while not f.readImage():
        pass
    f.convertImage(0x01)
    result = f.searchTemplate()
    position = result[0]
    if position == -1:
        print('No match found!')
        return
    # Find user
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, name FROM users WHERE finger_id=?", (position,))
    row = cur.fetchone()
    if row:
        user_id, name = row
        print(f'{name} authenticated for {action}')
        cur.execute("INSERT INTO logs (user_id, action) VALUES (?, ?)", (user_id, action))
        db.commit()
    else:
        print('User not registered!')
    db.close()

# Example usage menu
if __name__ == '__main__':
    print("1. Enroll User\n2. Entry\n3. Exit")
    choice = input("Choose: ")
    if choice == '1':
        name = input("Enter user name: ")
        enroll_user(name)
    elif choice == '2':
        authenticate_and_log('entry')
    elif choice == '3':
        authenticate_and_log('exit')