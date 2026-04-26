import os
import numpy as np
import uuid
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.contrib.auth import logout
import torch
import clip
from PIL import Image
from sklearn.metrics.pairwise import cosine_similarity
from .size_predictor import detect_gender
from .size_predictor import predict_size
from .models import Dress
from .utils import detect_skin_tone
from .stylist_engine import generate_outfit
from django.templatetags.static import static
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .models import User, Dress, Recommendation
from django.db.models import Count

# 🔐 ADMIN LOGIN
def admin_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user and user.is_admin:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            return render(request, 'admin_login.html', {'error': 'Not an admin'})

    return render(request, 'admin_login.html')


# 🔐 ADMIN DASHBOARD
def admin_dashboard(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    return render(request, 'admin_dashboard.html')


# 👨‍💼 MANAGE USERS
def manage_users(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    users = User.objects.all()
    return render(request, 'manage_users.html', {'users': users})
    user = User.objects.get(id=id)

    if user.is_admin:
        return redirect('manage_users')  # don't delete admin

    user.delete()
    return redirect('manage_users')


def delete_user(request, id):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    User.objects.get(id=id).delete()
    return redirect('manage_users')


def block_user(request, id):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    user = User.objects.get(id=id)
    user.is_active = False
    user.save()
    return redirect('manage_users')


# 👗 MANAGE DRESSES
def manage_dresses(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    dresses = Dress.objects.all()
    return render(request, 'manage_dresses.html', {'dresses': dresses})


def add_dress(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    if request.method == 'POST':
        name = request.POST['name']
        category = request.POST['category'].lower()
        color = request.POST['color']
        gender = request.POST['gender'].lower() # ✅ NEW
        image = request.FILES['image']

        Dress.objects.create(
            name=name,
            category=category,
            color=color,
            gender=gender,   # ✅ SAVE
            image=image
        )

        return redirect('manage_dresses')

    return render(request, 'add_dress.html')

def edit_dress(request, id):
    dress = Dress.objects.get(id=id)

    if request.method == "POST":
        dress.name = request.POST['name']
        dress.category = request.POST['category']
        dress.gender = request.POST['gender']
        dress.color = request.POST.get('color')

        if request.FILES.get('image'):
            dress.image = request.FILES['image']

        dress.save()
        return redirect('manage_dresses')

    return render(request, 'edit_dress.html', {'dress': dress})
def delete_dress(request, id):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    Dress.objects.get(id=id).delete()
    return redirect('manage_dresses')


# 📊 ANALYTICS
def admin_analytics(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    total_users = User.objects.count()
    total_dresses = Dress.objects.count()

    popular = Recommendation.objects.values('dress') \
        .annotate(count=Count('dress')) \
        .order_by('-count')[:5]

    return render(request, 'analytics.html', {
        'users': total_users,
        'dresses': total_dresses,
        'popular': popular
    })


# 👗 STYLIST CONTROL
def make_stylist(request, id):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    user = User.objects.get(id=id)
    user.is_stylist = True
    user.save()
    return redirect('manage_users')


def remove_stylist(request, id):
    if not request.user.is_authenticated or not request.user.is_admin:
        return redirect('admin_login')

    user = User.objects.get(id=id)
    user.is_stylist = False
    user.save()
    return redirect('manage_users')
# =========================
# 🏠 HOME
# =========================
def home(request):
    return render(request, 'home.html')


# =========================
# 🚪 LOGOUT
# =========================
def logout_view(request):
    request.session.flush()
    logout(request)
    return redirect('home')


# =========================
# 🧠 AI EXPLANATION (SMART)
# =========================
def generate_explanation(dress, user_data):

    occasion = user_data.get("occasion")
    color = getattr(dress, "color", "dark")

    if occasion == "party":
        return f"For party occasions, {color} shades with stylish fits enhance your appearance."

    if occasion == "casual":
        return "This outfit is perfect for comfortable and stylish daily wear."

    if occasion == "traditional":
        return "This outfit gives a classic and elegant traditional look."

    return "This outfit matches your preferences and current fashion trends."


# =========================
# 🧠 FEATURE EXTRACTION (SIMILARITY)
# =========================
def extract_features(image_path):
    image = preprocess(Image.open(image_path)).unsqueeze(0).to(device)

    with torch.no_grad():
        features = model.encode_image(image)

    return features.cpu().numpy().reshape(1, -1)


# =========================
# 🔍 FIND SIMILAR DRESSES
# =========================
def find_similar(uploaded_img_path):

    print("🔥 find_similar STARTED")

    uploaded_feat = extract_features(uploaded_img_path)
    results = []

    for dress in Dress.objects.all():

        dress_path = os.path.join(settings.MEDIA_ROOT, str(dress.image))
        print("Checking path:", dress_path)

        if os.path.exists(dress_path):

            print("✅ Found:", dress.name)

            feat = extract_features(dress_path)

            score = cosine_similarity(uploaded_feat, feat)[0][0]

            print("Score:", score)

            results.append((dress, score))

        else:
            print("❌ Not found:", dress_path)

    print("TOTAL MATCHES:", len(results))

    results.sort(key=lambda x: x[1], reverse=True)

    return results[:5]
def get_female_accessories(occasion):
    folder_path = os.path.join(
        settings.BASE_DIR,
        "static/stylist/female/accessories"
    )

    accessories = []

    if os.path.exists(folder_path):
        for file in os.listdir(folder_path):

            name = file.lower()

            # 🔥 MAIN FIX
            if f"_{occasion}_" in name or name.endswith(f"_{occasion}.jpg") or f"{occasion}_" in name:
                accessories.append(
                    static(f"stylist/female/accessories/{file}")
                )

    return accessories
def get_male_footwear(occasion):
    folder_path = os.path.join(
        settings.BASE_DIR,
        "static/stylist/male/footwear"
    )

    footwear = []

    if os.path.exists(folder_path):
        for file in os.listdir(folder_path):

            name = file.lower()
            tags = name.replace(".jpg", "").split("_")
            print("📂 Checking file:", file)
            print("👉 Match check:", occasion, "in", file.lower())
            if occasion in tags:
                footwear.append(
                    static(f"stylist/male/footwear/{file}")
                )

    return footwear
def get_male_accessories(occasion):
    folder_path = os.path.join(
        settings.BASE_DIR,
        "static/stylist/male/accessories"
    )

    accessories = []

    if os.path.exists(folder_path):
        for file in os.listdir(folder_path):

            name = file.lower()
            tags = name.replace(".jpg", "").split("_")

            if occasion in tags:
                accessories.append(
                    static(f"stylist/male/accessories/{file}")
                )

    return accessories
# =========================
# 📊 DASHBOARD FIX
# =========================
from django.contrib.auth.decorators import login_required

@login_required
def similar_view(request):
    similar_dresses = None

    if request.method == "POST":
        dress_image = request.FILES.get("dress_image")

        if dress_image:
            from django.core.files.storage import FileSystemStorage
            fs = FileSystemStorage()

            filename = fs.save(dress_image.name, dress_image)
            img_path = fs.path(filename)

            similar_dresses = find_similar(img_path)

    return render(request, "similar.html", {
        "similar_dresses": similar_dresses
    })
@login_required
def dashboard(request):
    predicted_size=None
    confidence=None
    recommendations_with_reason = None
    similar_dresses = None
    outfit=None
    person_path=None
    occasion=None
    occasion = request.POST.get("occasion", "").strip().lower()
    fs = FileSystemStorage()
    gender = None   # ADD THIS
    person_path = request.session.get("person_path")  # MOVE HERE
    print("🔥 METHOD:", request.method)
    print("🔥 POST:", request.POST)
    print("🔥 FILES:", request.FILES)
# =========================
# STEP 1: SIZE
# =========================
    if request.method == "POST" and "find_size" in request.POST:

        request.session.pop("predicted_size", None)
        request.session.pop("confidence", None)
        request.session.pop("user_image", None)

        person_image = request.FILES.get("person_image")

        if person_image:
            filename = fs.save(str(uuid.uuid4()) + "_" + person_image.name, person_image)
            person_path = fs.path(filename)
            request.session["person_path"] = person_path 

            gender = detect_gender(person_path)
            print("Detected Gender:", gender)

            predicted_size, confidence = predict_size(person_path, gender)

            request.session["predicted_size"] = predicted_size
            request.session["confidence"] = confidence
            request.session["user_image"] = fs.url(filename)


    # =========================
    # STEP 2: RECOMMENDATION
    # =========================
    if request.method == "POST" and "apply_filter" in request.POST:

        print("🔥 APPLY FILTER CLICKED")

        gender = request.POST.get("gender", "").strip().lower()
        occasion = request.POST.get("occasion", "").strip().lower()

        print("👉 GENDER:", gender)
        print("👉 OCCASION:", occasion)
        if person_path and gender:
            skin_tone = detect_skin_tone(person_path)
            outfit = generate_outfit(gender, skin_tone, occasion)
        dresses = Dress.objects.filter(
            gender__iexact=gender,
            category__iexact=occasion
        )

        recommendations_with_reason = []

        for dress in dresses:
            recommendations_with_reason.append({
                "dress": dress,
                "reason": generate_explanation(dress, {
                    "occasion": occasion
                })
            })

        print("Recommendations count:", len(recommendations_with_reason))


    # =========================
    # STEP 3: SIMILARITY
    # =========================
    if request.method == "POST" and "find_similar" in request.POST:

        print("🔥 SIMILAR BUTTON CLICKED")

        dress_image = request.FILES.get("dress_image")

        if dress_image:
            print("🔥 FILE RECEIVED")

            filename = fs.save(dress_image.name, dress_image)
            img_path = fs.path(filename)

            similar_dresses = find_similar(img_path)

            print("RESULT:", similar_dresses)

        else:
            print("❌ NO FILE RECEIVED")
    # ================= AI STYLIST =================

    makeup_images = []
    hairstyle_images = []
    footwear_images = []
    accessory_images = []

    person_path = request.session.get("person_path")

    if person_path and gender:

        skin_tone = detect_skin_tone(person_path)

        # FEMALE
        if gender == "female":

            # 💄 MAKEUP
            if skin_tone == "fair":
                makeup_images = [
                    static("stylist/female/makeup/fair/fair1.jpg"),
                    static("stylist/female/makeup/fair/fair2.jpg"),
                    static("stylist/female/makeup/fair/fair3.jpg"),
                    static("stylist/female/makeup/fair/fair4.jpg"),
                    static("stylist/female/makeup/fair/fair5.jpg"),
                    static("stylist/female/makeup/fair/fair6.jpg"),
                ]

            elif skin_tone == "medium":
                makeup_images = [
                    static("stylist/female/makeup/medium/medium1.jpg"),
                    static("stylist/female/makeup/medium/medium2.jpg"),
                    static("stylist/female/makeup/medium/medium3.jpg"),
                    static("stylist/female/makeup/medium/medium4.jpg"),
                    static("stylist/female/makeup/medium/medium5.jpg"),
                    static("stylist/female/makeup/medium/medium6.jpg"),
                ]

            else:  # dark
                makeup_images = [
                    static("stylist/female/makeup/dark/dark1.jpg"),
                    static("stylist/female/makeup/dark/dark2.jpg"),
                    static("stylist/female/makeup/dark/dark3.jpg"),
                    static("stylist/female/makeup/dark/dark4.jpg"),
                    static("stylist/female/makeup/dark/dark5.jpg"),
                    static("stylist/female/makeup/dark/dark6.jpg"),
                ]

            # 💇‍♀️ HAIRSTYLE
            hairstyle_images = [
                static("stylist/female/hairstyle/hair1.jpg"),
                static("stylist/female/hairstyle/hair2.jpg"),
                static("stylist/female/hairstyle/hair3.jpg"),
                static("stylist/female/hairstyle/hair4.jpg"),
                static("stylist/female/hairstyle/hair5.jpg"),
                static("stylist/female/hairstyle/hair6.jpg"),
                static("stylist/female/hairstyle/hair7.jpg"),
                static("stylist/female/hairstyle/hair8.jpg"),
                static("stylist/female/hairstyle/hair9.jpg"),
                static("stylist/female/hairstyle/hair10.jpg"),
                static("stylist/female/hairstyle/hair11.jpg"),
                static("stylist/female/hairstyle/hair12.jpg"),
                static("stylist/female/hairstyle/hair13.jpg"),
                static("stylist/female/hairstyle/hair14.jpg"),
                static("stylist/female/hairstyle/hair15.jpg"),
                static("stylist/female/hairstyle/hair16.jpg"),
                static("stylist/female/hairstyle/hair17.jpg"),
                static("stylist/female/hairstyle/hair18.jpg"),
                static("stylist/female/hairstyle/hair19.jpg"),
                static("stylist/female/hairstyle/hair20.jpg"),
            ]

            # 👠 FOOTWEAR (OCCASION BASED)

            if occasion == "party":
                footwear_images = [
                    static("stylist/female/footwear/party/heels1.jpg"),
                    static("stylist/female/footwear/party/heels2.jpg"),
                    static("stylist/female/footwear/party/heels3.jpg"),
                    static("stylist/female/footwear/party/heels4.jpg"),
                    static("stylist/female/footwear/party/heels5.jpg"),
                    static("stylist/female/footwear/party/heels6.jpg"),
                ]

            elif occasion == "casual":
                footwear_images = [
                    static("stylist/female/footwear/casual/casual1.jpg"),
                    static("stylist/female/footwear/casual/casual2.jpg"),
                    static("stylist/female/footwear/casual/casual3.jpg"),
                    static("stylist/female/footwear/casual/casual4.jpg"),
                    static("stylist/female/footwear/casual/casual5.jpg"),
                    static("stylist/female/footwear/casual/casual6.jpg"),
                    static("stylist/female/footwear/casual/casual7.jpg")
                    
                ]

            elif occasion == "traditional":
                footwear_images = [
                    static("stylist/female/footwear/traditional/trad1.jpg"),
                    static("stylist/female/footwear/traditional/trad2.jpg"),
                    static("stylist/female/footwear/traditional/trad3.jpg"),
                    static("stylist/female/footwear/traditional/trad4.jpg"),
                ]

            # 💍 ACCESSORIES
            # 💍 ACCESSORIES (SMART FILTER)
            accessory_images = get_female_accessories( occasion)

        # MALE
        else:

            hairstyle_images = [
                static("stylist/male/hairstyle/hair1.jpg"),
                static("stylist/male/hairstyle/hair2.jpg"),
            ]

            footwear_images = get_male_footwear(occasion)

            accessory_images = get_male_accessories(occasion)

    return render(request, "dashboard.html", {
        "predicted_size":predicted_size,
        "confidence": confidence,
        "user_image": request.session.get("user_image"),
        "recommendations": recommendations_with_reason,
        "similar_dresses": similar_dresses,
        "outfit":outfit,
        "makeup_images": makeup_images,
        "hairstyle_images": hairstyle_images,
        "footwear_images": footwear_images,
        "accessory_images": accessory_images,

})
