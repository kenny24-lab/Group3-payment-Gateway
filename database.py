import sqlite3


class SQLiteRepository:


    def __init__(self, db_name="payments.db"):

        self.connection = sqlite3.connect(
            db_name
        )

        self.create_table()



    def create_table(self):

        cursor = self.connection.cursor()


        cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            tx_id TEXT UNIQUE,

            amount REAL,

            recipient TEXT,

            status TEXT,

            gateway TEXT

        )
        """)


        self.connection.commit()



    def get_transaction(self, tx_id):

        cursor = self.connection.cursor()


        cursor.execute(
            """
            SELECT * FROM transactions
            WHERE tx_id=?
            """,
            (tx_id,)
        )


        row = cursor.fetchone()


        if row:

            return {

                "tx_id": row[1],
                "amount": row[2],
                "recipient": row[3],
                "status": row[4],
                "gateway": row[5]

            }


        return None




    def record_transaction(
            self,
            tx_id,
            amount,
            recipient,
            status,
            gateway):


        cursor = self.connection.cursor()


        cursor.execute(
            """
            INSERT INTO transactions
            (tx_id,amount,recipient,status,gateway)

            VALUES(?,?,?,?,?)
            """,

            (
                tx_id,
                amount,
                recipient,
                status,
                gateway
            )
        )


        self.connection.commit()