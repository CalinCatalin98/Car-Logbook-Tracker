import sqlite3
from datetime import datetime
import csv
import os

DB_FILE = "car_logbook.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS car_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            action TEXT NOT NULL,
            cost REAL NOT NULL,
            mileage INTEGER,
            part TEXT,
            notes TEXT
        );
    """)


    conn.commit()

    conn.close()

def show_menu():

    print("\n===== CAR LOGBOOK TRACKER =====")
    print("1. Noteaza interventie la masina")
    print("2. Vezi toate interventiile")
    print("3. Total bani investiti in masina")
    print("4. Filtreaza interventii dupa an sau luna (ex: 2025 sau 2025-11)")
    print("5. Exporta tot in CSV")
    print("6. Sterge tot logul")
    print("7. Iesire")
    print("================================\n")

def add_log():
 
    action = input("Ce ai facut la masina (ex: Schimb ulei, Diagnoza, Placute frana): ")

    cost_text = input("Cost (RON): ")
  
    mileage_text = input("Kilometri la bord [ENTER daca nu vrei sa pui]: ")

    part = input("Consumabil / parte schimbata [optional, ENTER daca nu e cazul]: ")
    notes = input("Observatii [optional]: ")
  
    date_text = input("Data interventiei (YYYY-MM-DD) [ENTER pentru azi]: ")


    try:
        cost = float(cost_text)
    except ValueError:
        print("Cost invalid! Trebuie sa fie un numar.")
        return


    if mileage_text.strip() == "":
        mileage = None
    else:
      
        try:
            mileage = int(mileage_text)
        except ValueError:
            print("Kilometraj invalid! Trebuie sa fie numar intreg.")
            return


    if date_text.strip() == "":
        date_str = datetime.today().strftime("%Y-%m-%d")
    else:
     
        try:
            dt = datetime.strptime(date_text, "%Y-%m-%d")
            date_str = dt.strftime("%Y-%m-%d")
        except ValueError:
            print("Data invalidă, trebuie să fie YYYY-MM-DD")
            return


    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute(
        "INSERT INTO car_logs (date, action, cost, mileage, part, notes) VALUES (?, ?, ?, ?, ?, ?);",
        (date_str, action, cost, mileage, part if part.strip() != "" else None, notes if notes.strip() != "" else None)
    )

 
    conn.commit()
    conn.close()

    print("✅ Interventia a fost notata cu succes!")

def list_logs():

    if not os.path.exists(DB_FILE):
        print("❗ Nu exista inca loguri. Ruleaza prima oara programul.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM car_logs ORDER BY date DESC, id DESC;")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("📭 Nu exista interventii notate.")
        return

    print("\n--- Toate interventiile ---")
    for row in rows:
        print(f"#{row['id']} | {row['date']} | {row['action']} | {row['cost']} RON | {row['mileage'] if row['mileage'] else '-'} km | {row['part'] if row['part'] else '-'} | {row['notes'] if row['notes'] else '-'}")

def total_cost():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(cost) FROM car_logs;")
    result = cursor.fetchone()
    conn.close()

    total = result[0]
    if total is None:
        print("💸 Niciun ban investit (nu exista interventii).")
    else:
        print(f"💰 Total investit in masina: {round(total, 2)} RON")

def export_csv():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM car_logs ORDER BY date ASC, id ASC;")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("❗ Nu exista loguri de exportat!")
        return

    filename = "export.csv"

    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "date", "action", "cost", "mileage", "part", "notes"])
        for row in rows:
            writer.writerow([row["id"], row["date"], row["action"], row["cost"], row["mileage"], row["part"], row["notes"]])

    print(f"✅ Antrenamentele au fost exportate in fisierul '{filename}'.")

def clear_logs():
    confirm = input("⚠ Esti sigur ca vrei sa stergi tot logul? (da/nu): ")
    if confirm.lower() != "da":
        print("🚫 Operatiune anulata.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM car_logs;")
    conn.commit()
    conn.close()

    print("🗑️ Toate logurile au fost șterse!")

def main():
    init_db()

    while True:
        show_menu()
        option = input("👉 Alege o optiune (1-7): ")

        if option == "1":
            add_log()
        elif option == "2":
            list_logs()
        elif option == "3":
            total_cost()
        elif option == "4":
            month = input("An sau luna (YYYY sau YYYY-MM): ")
            print("⚙️ Momentan e demo, scriem exact march text doar. În versiunea 3.0 punem filtrare completă!")
        elif option == "5":
            export_csv()
        elif option == "6":
            clear_logs()
        elif option == "7":
            print("👋 La revedere, drumuri bune!")
            break
        else:
            print("❌ Optiune invalida! Incearca din nou.")

if __name__ == "__main__":
    main()
