from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import FriendRequest, Chat
from .forms import Chat_Content_Forms


# ------------------------
# SIGNUP
# ------------------------
def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if not User.objects.filter(username=username).exists():
            User.objects.create_user(
                username=username,
                password=password
            )
            return redirect("login")

    return render(request, "sign.html")


# ------------------------
# LOGIN
# ------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:
            login(request, user)
            return redirect("profile")

    return render(request, "log.html")


# ------------------------
# LOGOUT
# ------------------------
@login_required
def log_outt(request):
    logout(request)
    return redirect("login")


# ------------------------
# HOME PAGE
# ------------------------
@login_required
def profile(request):

    if request.method == "POST":
        form = Chat_Content_Forms(request.POST)

        if form.is_valid():
            form.save()
            return redirect("profile")

    current_user = request.user

    # Accepted friends
    accepted_requests = FriendRequest.objects.filter(
        status="accepted"
    ).filter(
        sender=current_user
    ) | FriendRequest.objects.filter(
        status="accepted"
    ).filter(
        receiver=current_user
    )

    accepted_user_ids = []

    for req in accepted_requests:
        if req.sender == current_user:
            accepted_user_ids.append(req.receiver.id)
        else:
            accepted_user_ids.append(req.sender.id)

    accepted_user_objects = User.objects.filter(
        id__in=accepted_user_ids
    )

    # New users (excluding self)
    all_users = User.objects.exclude(
        id__in=accepted_user_ids
    ).exclude(
        id=current_user.id
    )

    received_requests = FriendRequest.objects.filter(
        receiver=current_user,
        status="pending"
    )

    sent_requests = FriendRequest.objects.filter(
        sender=current_user,
        status="pending"
    )

    datacontent = Chat.objects.all().order_by("id")

    context = {
        "all_users": all_users,
        "received_requests": received_requests,
        "sent_requests": sent_requests,
        "accepted_user_objects": accepted_user_objects,
        "datacontent": datacontent,
    }

    return render(request, "alluser.html", context)


# ------------------------
# SEND REQUEST
# ------------------------
@login_required
def send_request(request, user_id):

    receiver = get_object_or_404(User, id=user_id)

    if receiver != request.user:

        already_exists = FriendRequest.objects.filter(
            sender=request.user,
            receiver=receiver
        ).exists()

        if not already_exists:
            FriendRequest.objects.create(
                sender=request.user,
                receiver=receiver
            )

    return redirect("profile")


# ------------------------
# ACCEPT REQUEST
# ------------------------
@login_required
def accept_request(request, request_id):

    friend_request = get_object_or_404(
        FriendRequest,
        id=request_id,
        receiver=request.user
    )

    friend_request.status = "accepted"
    friend_request.save()

    return redirect("profile")


# ------------------------
# DECLINE REQUEST
# ------------------------
@login_required
def decline_request(request, request_id):

    friend_request = get_object_or_404(
        FriendRequest,
        id=request_id,
        receiver=request.user
    )

    friend_request.status = "declined"
    friend_request.save()

    return redirect("profile")


# ------------------------
# UNFOLLOW
# ------------------------
@login_required
def unfollow(request, user_id):

    friend = get_object_or_404(User, id=user_id)

    FriendRequest.objects.filter(
        sender=request.user,
        receiver=friend,
        status="accepted"
    ).delete()

    FriendRequest.objects.filter(
        sender=friend,
        receiver=request.user,
        status="accepted"
    ).delete()

    return redirect("profile")


# ------------------------
# USER PROFILE
# ------------------------
@login_required
def user_profile(request, user_id):

    user = get_object_or_404(User, id=user_id)

    return render(
        request,
        "user_profile.html",
        {"user": user}
    )


# ------------------------
# EDIT PROFILE
# ------------------------
@login_required
def edit_profile(request):

    if request.method == "POST":

        request.user.first_name = request.POST.get(
            "first_name"
        )

        request.user.last_name = request.POST.get(
            "last_name"
        )

        request.user.email = request.POST.get(
            "email"
        )

        request.user.save()

        return redirect("profile")

    return render(request, "edit_profile.html")