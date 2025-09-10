from django.contrib import admin
from .models import Book, LoanHistory, Reservation, Notification

admin.site.register(Book)
admin.site.register(LoanHistory)
admin.site.register(Reservation)
admin.site.register(Notification)