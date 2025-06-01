from memos.choices import MemosStatusChoices, MemoAgreementStageChoices, MemoAgreementDecisionChoices
from memos.models import MemoAgreementModel, MemosModel


class MemoStateMachine:
    def __init__(self, memo: MemosModel):
        self.memo = memo

    def transition(self, new_status: str):
        if new_status == MemosStatusChoices.AGREEMENT:
            self._create_agreement_stages()
        elif new_status == MemosStatusChoices.TRANSFERRED_PAYMENT:
            self._create_accountant_agreement()
        elif new_status == MemosStatusChoices.WAITING_DOCUMENTS:
            self._create_closed_by_agreement()

    def _create_agreement_stages(self):
        if self.memo.initiator:
            exists = MemoAgreementModel.objects.filter(
                memo=self.memo,
                stage=MemoAgreementStageChoices.CREATED
            ).exists()
            if not exists:
                MemoAgreementModel.objects.create(
                    memo=self.memo,
                    employee=self.memo.initiator,
                    stage=MemoAgreementStageChoices.CREATED
                )
        familiarizer = self.memo.chain_of_agreement.familiarizer
        if familiarizer:
            exists = MemoAgreementModel.objects.filter(
                memo=self.memo,
                stage=MemoAgreementStageChoices.FAMILIARIZATION
            ).exists()
            if not exists:
                MemoAgreementModel.objects.create(
                    memo=self.memo,
                    employee=familiarizer,
                    stage=MemoAgreementStageChoices.FAMILIARIZATION
                )
        exists = MemoAgreementModel.objects.filter(
            stage=MemoAgreementStageChoices.AGREEMENT,
            memo=self.memo,
            decision=MemoAgreementDecisionChoices.REJECT).exists()
        if exists:
            MemoAgreementModel.objects.filter(stage=MemoAgreementStageChoices.AGREEMENT, memo=self.memo).delete()
        stages = self.memo.chain_of_agreement.chain_of_agreement_stages.order_by("order")
        first_stage = stages.first()
        if first_stage:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=first_stage.agreement_by,
                stage=MemoAgreementStageChoices.AGREEMENT
            )

    def _create_accountant_agreement(self):
        accountant = self.memo.chain_of_agreement.accountant
        if accountant:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=accountant,
                stage=MemoAgreementStageChoices.PAYMENT_CONFIRMATION
            )

    def _create_closed_by_agreement(self):
        closed_by = self.memo.chain_of_agreement.closed_by
        if closed_by:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=closed_by,
                stage=MemoAgreementStageChoices.WAITING_DOCUMENTS
            )
