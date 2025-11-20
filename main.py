import psycopg2


def create_db(conn):
    with conn.cursor() as cur:
        cur.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id SERIAL PRIMARY KEY,
            first_name VARCHAR(40) NOT NULL,
            last_name VARCHAR(40) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL
        );
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS phones (
            id SERIAL PRIMARY KEY,
            client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
            phone VARCHAR(20) UNIQUE NOT NULL
        );
        """)
        conn.commit()


def add_client(conn, first_name, last_name, email, phones=None):
    with conn.cursor() as cur:
        cur.execute("""
        INSERT INTO clients(first_name, last_name, email) VALUES(%s, %s, %s) RETURNING id;
        """, (first_name, last_name, email))
        client_id = cur.fetchone()[0]

        if phones:
            for phone in phones:
                cur.execute("""
                INSERT INTO phones(client_id, phone) VALUES(%s, %s);
                """, (client_id, phone))

        conn.commit()
    return client_id


def add_phone(conn, client_id, phone):
    with conn.cursor() as cur:
        cur.execute("""
        INSERT INTO phones(client_id, phone) VALUES(%s, %s);
        """, (client_id, phone))
        conn.commit()


def change_client(conn, client_id, first_name=None, last_name=None, email=None):
    with conn.cursor() as cur:
        update_fields = []
        params = []

        if first_name:
            update_fields.append("first_name=%s")
            params.append(first_name)
        if last_name:
            update_fields.append("last_name=%s")
            params.append(last_name)
        if email:
            update_fields.append("email=%s")
            params.append(email)

        if update_fields:
            sql_query = "UPDATE clients SET " + ", ".join(update_fields) + " WHERE id=%s;"
            params.append(client_id)
            cur.execute(sql_query, params)
            conn.commit()


def delete_phone(conn, client_id, phone):
    with conn.cursor() as cur:
        cur.execute("""
        DELETE FROM phones WHERE client_id=%s AND phone=%s;
        """, (client_id, phone))
        conn.commit()


def delete_client(conn, client_id):
    with conn.cursor() as cur:
        cur.execute("""
        DELETE FROM clients WHERE id=%s;
        """, (client_id,))
        conn.commit()


def find_client(conn, first_name=None, last_name=None, email=None, phone=None):
    with conn.cursor() as cur:
        query = """
        SELECT c.id, c.first_name, c.last_name, c.email
        FROM clients c
        """

        conditions = []
        params = []

        if first_name:
            conditions.append("c.first_name = %s")
            params.append(first_name)
        if last_name:
            conditions.append("c.last_name = %s")
            params.append(last_name)
        if email:
            conditions.append("c.email = %s")
            params.append(email)
        if phone:
            query += "JOIN phones p ON c.id = p.client_id "
            conditions.append("p.phone = %s")
            params.append(phone)

        if conditions:
            query += "WHERE " + " AND ".join(conditions)

        query += ";"

        cur.execute(query, params)
        return cur.fetchall()


# --- Demonstration ---

with psycopg2.connect(database="clients_db_utf8", user="postgres", password="postgres") as conn:

    print("Step 1. Create DB structure:")
    create_db(conn)
    print("   Tables created.")

    print("\nStep 2. Add new client without phones:")
    client_id_1 = add_client(conn, "Ivan", "Ivanov", "ivanov@example.com")
    print(f"   Added client with id: {client_id_1}")

    print("\nStep 3. Add new client with phones:")
    client_id_2 = add_client(conn, "Maria", "Petrova", "petrova@example.com", ["+71234567890", "+79876543210"])
    print(f"   Added client with id: {client_id_2}")

    print("\nStep 4. Add phone for client with id 1:")
    add_phone(conn, client_id_1, "+70001112233")
    print("   Phone added.")

    print("\nStep 5. Change client name with id 1:")
    change_client(conn, client_id_1, first_name="Petr")
    print("   Name changed to 'Petr'.")

    print("\nStep 6. Find client by email 'petrova@example.com':")
    found_clients = find_client(conn, email="petrova@example.com")
    print(f"   Found clients: {found_clients}")

    print("\nStep 7. Find client by phone '+71234567890':")
    found_clients_phone = find_client(conn, phone="+71234567890")
    print(f"   Found clients: {found_clients_phone}")

    print("\nStep 8. Delete phone '+70001112233' for client with id 1:")
    delete_phone(conn, client_id_1, "+70001112233")
    print("   Phone deleted.")

    print("\nStep 9. Delete client with id 2:")
    delete_client(conn, client_id_2)
    print("   Client deleted.")

    print("\nStep 10. Check remaining clients in table:")
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM clients;")
        remaining_clients = cur.fetchall()
        print(f"   Remaining clients: {remaining_clients}")

print("\n--- Demonstration completed ---")