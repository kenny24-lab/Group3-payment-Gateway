import pytest
import os

from database import SQLiteRepository



@pytest.fixture
def database():

    db="test_payment.db"


    repo = SQLiteRepository(db)


    yield repo



    repo.connection.close()

    os.remove(db)




def test_insert_transaction(database):


    database.record_transaction(

        "TX100",
        500,
        "+250788888888",
        "SUCCESS",
        "PRIMARY"

    )


    result = database.get_transaction(
        "TX100"
    )


    assert result["status"]=="SUCCESS"



def test_duplicate_transaction(database):


    database.record_transaction(

        "TX200",
        100,
        "+250788888888",
        "SUCCESS",
        "PRIMARY"

    )


    with pytest.raises(Exception):

        database.record_transaction(

            "TX200",
            200,
            "+250788888888",
            "SUCCESS",
            "BACKUP"

        )



# Mock Lie Proof:
#
# Unit tests would pass because mocks do not check SQL.
# Integration tests use real SQLite database,
# therefore invalid table names or columns fail.