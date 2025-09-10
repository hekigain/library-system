from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .models import Book, LoanHistory, Reservation, Notification
from .forms import CustomUserCreationForm

def home(request):
    books = Book.objects.all().order_by('title')
    return render(request, 'catalog/home.html', {'books': books})

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    last_borrower = book.get_last_borrower()
    is_reserved_by_user = False
    if request.user.is_authenticated:
        is_reserved_by_user = Reservation.objects.filter(book=book, user=request.user).exists()
    
    context = {
        'book': book,
        'last_borrower': last_borrower,
        'is_reserved_by_user': is_reserved_by_user,
    }
    return render(request, 'catalog/book_detail.html', context)

@login_required
def checkout_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.status == 'available':
        book.status = 'checked_out'
        book.current_borrower = request.user
        book.due_date = timezone.now().date() + timedelta(days=14) # 2週間貸出
        book.save()
        LoanHistory.objects.create(book=book, user=request.user)
    return redirect('book_detail', pk=pk)

@login_required
def return_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.current_borrower == request.user:
        # 貸出履歴を更新
        loan = LoanHistory.objects.filter(book=book, user=request.user, return_date__isnull=True).first()
        if loan:
            loan.return_date = timezone.now()
            loan.save()
        
        # 予約があるか確認
        next_reservation = Reservation.objects.filter(book=book).first()
        if next_reservation:
            # 次の予約者に通知
            Notification.objects.create(
                user=next_reservation.user,
                message=f'予約していた本「{book.title}」が返却され、貸出可能になりました。'
            )
            # 予約者に本を自動で割り当てる（ここでは通知のみ）
            # 必要であれば、ここで自動的に貸出中にするロジックも追加可能
            book.status = 'available'
            book.current_borrower = None
            book.due_date = None
        else:
            book.status = 'available'
            book.current_borrower = None
            book.due_date = None
        book.save()
    return redirect('book_detail', pk=pk)

@login_required
def reserve_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.status == 'checked_out' and not Reservation.objects.filter(book=book, user=request.user).exists():
        Reservation.objects.create(book=book, user=request.user)
        # 現在の借主に通知
        if book.current_borrower:
            Notification.objects.create(
                user=book.current_borrower,
                message=f'あなたが借りている本「{book.title}」に予約が入りました。返却期限を守ってください。'
            )
    return redirect('book_detail', pk=pk)

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def my_page(request):
    borrowed_books = Book.objects.filter(current_borrower=request.user)
    reservations = Reservation.objects.filter(user=request.user)
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-timestamp')
    
    # 予約待ち順位の計算
    reservation_with_rank = []
    for r in reservations:
        rank = list(Reservation.objects.filter(book=r.book)).index(r) + 1
        reservation_with_rank.append({'reservation': r, 'rank': rank})
        
    context = {
        'borrowed_books': borrowed_books,
        'reservations': reservation_with_rank,
        'notifications': notifications,
    }
    return render(request, 'catalog/my_page.html', context)

@login_required
def mark_notification_as_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('my_page')