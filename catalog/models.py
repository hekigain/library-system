from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Book(models.Model):
    STATUS_CHOICES = (
        ('available', '利用可能'),
        ('checked_out', '貸出中'),
    )
    title = models.CharField(max_length=200, verbose_name="タイトル")
    author = models.CharField(max_length=100, verbose_name="著者")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', verbose_name="状態")
    current_borrower = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='borrowed_books', verbose_name="現在の借主")
    due_date = models.DateField(null=True, blank=True, verbose_name="返却期限")

    def __str__(self):
        return self.title

    # 最後に本を借りたユーザーを取得するメソッド
    def get_last_borrower(self):
        last_loan = self.loanhistory_set.order_by('-checkout_date').first()
        return last_loan.user if last_loan else None

class LoanHistory(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="本")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="ユーザー")
    checkout_date = models.DateTimeField(auto_now_add=True, verbose_name="貸出日")
    return_date = models.DateTimeField(null=True, blank=True, verbose_name="返却日")

    def __str__(self):
        return f"{self.book.title} - {self.user.username}"

class Reservation(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="本")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="ユーザー")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="予約日時")

    class Meta:
        ordering = ['timestamp'] # 予約は古い順

    def __str__(self):
        return f"Reservation for {self.book.title} by {self.user.username}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="通知対象ユーザー")
    message = models.TextField(verbose_name="メッセージ")
    is_read = models.BooleanField(default=False, verbose_name="既読")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")

    def __str__(self):
        return f"Notification for {self.user.username}"