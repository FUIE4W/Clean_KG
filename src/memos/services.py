from memos.models import MemoAgreementModel
from django.db import transaction


class MemoStateMachine:
    def __init__(self, memo):
        self.memo = memo

    def transition(self, new_status: str):
        old_status = self.memo.status

        if old_status == new_status:
            return

        with transaction.atomic():
            if new_status == "agreement":
                self._create_agreement_stages()
            elif new_status == "transferred_payment":
                self._create_accountant_agreement()
            elif new_status == "waiting_documents":
                self._create_closed_by_agreement()

            self.memo.status = new_status
            self.memo.save()

    def _create_agreement_stages(self):
        if self.memo.initiator:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=self.memo.initiator,
                stage="created"
            )
        familiarizer = self.memo.chain_of_agreement.familiarizer
        if familiarizer:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=familiarizer,
                stage="familiarization"
            )
        stages = self.memo.chain_of_agreement.chain_of_agreement_stages.order_by("order")
        first_stage = stages.first()
        if first_stage:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=first_stage.agreement_by,
                stage="agreement"
            )

    def _create_accountant_agreement(self):
        accountant = self.memo.chain_of_agreement.accountant
        if accountant:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=accountant,
                stage="payment_confirmation"
            )

    def _create_closed_by_agreement(self):
        closed_by = self.memo.chain_of_agreement.closed_by
        if closed_by:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=closed_by,
                stage="payment_confirmation"
            )
