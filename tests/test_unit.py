import pytest
from unittest.mock import Mock, patch

from payment_router import PaymentRouter



@pytest.fixture
def router():

    repo = Mock()

    primary = Mock()

    backup = Mock()


    return PaymentRouter(
        repo,
        primary,
        backup
    )



def test_missing_api_key(router, monkeypatch):

    monkeypatch.delenv(
        "PAYMENT_GATEWAY_API_KEY",
        raising=False
    )


    router.api_key=None


    with pytest.raises(
        PermissionError
    ):

        router.execute_transaction(
            "TX1",
            100,
            "+250788888888"
        )




def test_debug_key_block(router):

    router.api_key="DEBUG_MODE_KEY"


    with pytest.raises(
        PermissionError
    ):

        router.execute_transaction(
            "TX1",
            100,
            "+250788888888"
        )




def test_idempotency(router):

    router.api_key="SECRET"

    router.repo.get_transaction.return_value={

        "status":"SUCCESS"

    }


    result = router.execute_transaction(
        "TX1",
        100,
        "+250788888888"
    )


    assert result=="ALREADY_PROCESSED"


    router.primary_gw.process_payment.assert_not_called()



def test_primary_retry(router):

    router.api_key="SECRET"


    router.primary_gw.process_payment.side_effect=[

        Exception(),
        True

    ]


    result = router.execute_transaction(

        "TX2",
        200,
        "+250788888888"

    )


    assert result=="COMPLETED_PRIMARY"

    router.repo.record_transaction.assert_called_with(
        "TX2",
        200,
        "+250788888888",
        "SUCCESS",
        "PRIMARY"
    )




def test_all_gateway_failure(router):

    router.api_key="SECRET"


    router.primary_gw.process_payment.side_effect=Exception()

    router.backup_gw.process_payment.side_effect=Exception()



    with pytest.raises(RuntimeError):

        router.execute_transaction(
            "TX3",
            100,
            "+250788888888"
        )


def test_invalid_amount(router):

    router.api_key="SECRET"


    with pytest.raises(ValueError):

        router.execute_transaction(
            "TX006",
            0,
            "+250788888888"
        )


def test_invalid_phone(router):

    router.api_key="SECRET"


    with pytest.raises(ValueError):

        router.execute_transaction(
            "TX007",
            100,
            "0788888888"
        )

def test_backup_gateway(router):

    router.api_key="SECRET"


    router.primary_gw.process_payment.side_effect = Exception()


    router.backup_gw.process_payment.return_value = True



    result = router.execute_transaction(

        "TX008",
        500,
        "+250788888888"

    )


    assert result == "COMPLETED_BACKUP"


    router.repo.record_transaction.assert_called_with(

        "TX008",
        500,
        "+250788888888",
        "SUCCESS",
        "BACKUP"

    )


def test_failed_transaction_record(router):

    router.api_key="SECRET"


    router.primary_gw.process_payment.side_effect = Exception()


    router.backup_gw.process_payment.side_effect = Exception()



    with pytest.raises(RuntimeError):

        router.execute_transaction(

            "TX009",
            700,
            "+250788888888"

        )


    router.repo.record_transaction.assert_called_with(

        "TX009",
        700,
        "+250788888888",
        "FAILED",
        "NONE"

    )


 def test_empty_transaction_id(router):
    router.api_key = "SECRET"

    with pytest.raises(ValueError):
        router.execute_transaction(
            "",
            100,
            "+250788888888"
        )
