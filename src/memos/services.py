from memos.choices import (
    MemoAgreementDecisionChoices,
    MemoAgreementStageChoices,
    MemosStatusChoices,
)
from memos.models import MemoAgreementModel, MemosModel
from memos.utils import escape_telegram_markdown
from notifications.models import NotificationModel


class MemoStateMachine:
    def __init__(self, memo: MemosModel):
        self.memo = memo

    def transition(self, new_status: str):
        if new_status == MemosStatusChoices.AGREEMENT:
            self._create_agreement_stages()
            self._notify_familiarizer()
            self._notify_first_approver()
        elif new_status == MemosStatusChoices.REJECTED:
            self.notify_rejected()
        elif new_status == MemosStatusChoices.TRANSFERRED_PAYMENT:
            self._create_accountant_agreement()
            self.notify_approved()
        elif new_status == MemosStatusChoices.WAITING_DOCUMENTS:
            self._create_closed_by_agreement()
            self._notify_to_close()
        elif new_status == MemosStatusChoices.COMPLETED:
            self.notify_closed()

    def _create_agreement_stages(self):
        if self.memo.initiator:
            exists = MemoAgreementModel.objects.filter(
                memo=self.memo, stage=MemoAgreementStageChoices.CREATED
            ).exists()
            if not exists:
                MemoAgreementModel.objects.create(
                    memo=self.memo,
                    employee=self.memo.initiator,
                    stage=MemoAgreementStageChoices.CREATED,
                )
        familiarizer = self.memo.chain_of_agreement.familiarizer
        if familiarizer:
            exists = MemoAgreementModel.objects.filter(
                memo=self.memo, stage=MemoAgreementStageChoices.FAMILIARIZATION
            ).exists()
            if not exists:
                MemoAgreementModel.objects.create(
                    memo=self.memo,
                    employee=familiarizer,
                    stage=MemoAgreementStageChoices.FAMILIARIZATION,
                )
        exists = MemoAgreementModel.objects.filter(
            stage=MemoAgreementStageChoices.AGREEMENT,
            memo=self.memo,
            decision=MemoAgreementDecisionChoices.REJECT,
        ).exists()
        if exists:
            MemoAgreementModel.objects.filter(
                stage=MemoAgreementStageChoices.AGREEMENT, memo=self.memo
            ).delete()
        stages = self.memo.chain_of_agreement.chain_of_agreement_stages.order_by("order")
        first_stage = stages.first()
        if first_stage:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=first_stage.agreement_by,
                stage=MemoAgreementStageChoices.AGREEMENT,
            )

    def _create_accountant_agreement(self):
        accountant = self.memo.chain_of_agreement.accountant
        if accountant:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=accountant,
                stage=MemoAgreementStageChoices.PAYMENT_CONFIRMATION,
            )

    def _create_closed_by_agreement(self):
        closed_by = self.memo.chain_of_agreement.closed_by
        if closed_by:
            MemoAgreementModel.objects.create(
                memo=self.memo,
                employee=closed_by,
                stage=MemoAgreementStageChoices.WAITING_DOCUMENTS,
            )

    def _notify(self, user, title, memo: MemosModel):
        title = escape_telegram_markdown(title)
        number = escape_telegram_markdown(str(memo.id))
        amount = escape_telegram_markdown(str(memo.amount))
        due_date = escape_telegram_markdown(
            memo.payment_term.strftime("%d.%m.%Y") if memo.payment_term else ""
        )
        description = escape_telegram_markdown(memo.description or "")
        full_url = escape_telegram_markdown(f"https://example.com/{number}")

        content = f"""*{title}*

    *Заявка:* {number}  
    *Сумма:* {amount} сом  
    *Срок оплаты:* {due_date}"""

        if description:
            content += f"\n*Описание:* {description}"

        content += f"\n\n[Перейти к заявке]({full_url})"

        NotificationModel.objects.create(user=user, content=content)

    def _notify_familiarizer(self):
        familiarizer = self.memo.chain_of_agreement.familiarizer
        if familiarizer:
            self._notify(familiarizer.user, "ОЗНАКОМЬТЕСЬ с Заявкой", self.memo)

    def _notify_first_approver(self):
        first_stage = self.memo.chain_of_agreement.chain_of_agreement_stages.order_by(
            "order"
        ).first()
        if first_stage:
            self._notify(first_stage.agreement_by.user, "СОГЛАСУЙТЕ Заявку", self.memo)

    def _notify_cashier(self):
        accountant = self.memo.chain_of_agreement.accountant
        if accountant:
            self._notify(accountant.user, "Заявка СОГЛАСОВАНА", self.memo)

    def _notify_to_close(self):
        closed_by = self.memo.chain_of_agreement.closed_by
        if closed_by:
            self._notify(closed_by.user, "ЗАКРОЙТЕ Заявку", self.memo)

    def notify_rejected(self):
        self._notify(self.memo.initiator.user, "Заявка ОТКЛОНЕНА", self.memo)

    def notify_approved(self):
        self._notify(self.memo.initiator.user, "Заявка СОГЛАСОВАНА", self.memo)
        self._notify_cashier()

    def notify_paid(self):
        self._notify(self.memo.initiator.user, "Заявка ОПЛАЧЕНА", self.memo)

    def notify_closed(self):
        self._notify(self.memo.initiator.user, "Заявка ЗАКРЫТА", self.memo)
        stages = self.memo.chain_of_agreement.chain_of_agreement_stages.all()
        for stage in stages:
            self._notify(stage.agreement_by.user, "Заявка ЗАКРЫТА", self.memo)
