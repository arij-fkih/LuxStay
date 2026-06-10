import mysql.connector
from config import DB_CONFIG

def get_connection():
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"]
        )
        return conn
    except mysql.connector.Error as e:
        print(f"Erreur de connexion : {e}")
        return None

def init_db():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL,
            password VARCHAR(100) NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chambres (
            id INT AUTO_INCREMENT PRIMARY KEY,
            numero VARCHAR(10) NOT NULL,
            type ENUM('Single', 'Double') NOT NULL DEFAULT 'Single',
            vue ENUM('Mer', 'Piscine', 'Jardin') NOT NULL DEFAULT 'Mer',
            statut ENUM('Disponible', 'Occupée', 'En maintenance')
                NOT NULL DEFAULT 'Disponible',
            prix DECIMAL(10,2)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nom VARCHAR(100),
            prenom VARCHAR(100),
            telephone VARCHAR(20),
            email VARCHAR(100)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            client_id INT,
            chambre_id INT,
            date_arrivee DATE,
            date_depart DATE,
            statut ENUM('Confirmée', 'Non confirmée') NOT NULL DEFAULT 'Non confirmée',
            FOREIGN KEY (client_id) REFERENCES clients(id),
            FOREIGN KEY (chambre_id) REFERENCES chambres(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS factures (
            id INT AUTO_INCREMENT PRIMARY KEY,
            reservation_id INT,
            montant DECIMAL(10,2),
            date DATE,
            statut VARCHAR(20) DEFAULT 'impayée',
            FOREIGN KEY (reservation_id) REFERENCES reservations(id)
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM utilisateurs")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO utilisateurs (username, password) VALUES ('admin', 'admin')"
        )

    try:
        cursor.execute("""
            ALTER TABLE reservations
            MODIFY COLUMN statut
            ENUM('Confirmée', 'Non confirmée') NOT NULL DEFAULT 'Non confirmée'
        """)
    except Exception:
        pass  

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Base de données initialisée avec succès.")