def generate_outfit(gender, skin_tone, occasion):

    # 🎨 COLOR BASE
    if skin_tone == "fair":
        color = "Pastel / light shades"
    elif skin_tone == "medium":
        color = "Warm tones (olive, mustard, maroon)"
    else:
        color = "Bright bold colors (white, gold, royal blue)"

    # ================= FEMALE =================
    # ================= FEMALE =================
    if gender == "female":

        if skin_tone == "fair":
            makeup = "Soft pink nude makeup"
            makeup_imgs = [
                "styling/makeup/fair1.jpg",
                "styling/makeup/fair2.jpg",
                "styling/makeup/fair3.jpg"
                "styling/makeup/fair4.jpg",
                "styling/makeup/fair5.jpg",
                "styling/makeup/fair6.jpg"
            ]

        elif skin_tone == "medium":
            makeup = "Warm nude + bronze glow"
            makeup_imgs = [
                "styling/makeup/medium1.jpg",
                "styling/makeup/medium2.jpg",
                "styling/makeup/medium3.jpg"
                "styling/makeup/medium4.jpg",
                "styling/makeup/medium5.jpg",
                "styling/makeup/medium6.jpg"
            ]

        else:
            makeup = "Bold makeup with gold highlight"
            makeup_imgs = [
                "styling/makeup/dark1.jpg",
                "styling/makeup/dark2.jpg",
                "styling/makeup/dark3.jpg"
                "styling/makeup/dark4.jpg",
                "styling/makeup/dark5.jpg",
                "styling/makeup/dark6.jpg"
            ]

        # 💇 HAIR
        hairstyle = "Loose curls" if occasion=="party" else "Straight hair"
        hair_imgs = ["styling/hairstyle/curl1.jpg","styling/hairstyle/straight1.jpg"]

        # 👠 FOOTWEAR
        footwear = "Heels" if occasion=="party" else "Flats"
        foot_imgs = ["styling/footwear/heels1.jpg","styling/footwear/heels2.jpg"]

        # 💍 ACCESSORIES
        accessories = "Statement jewelry" if occasion=="party" else "Minimal jewelry"
        acc_imgs = ["styling/accessories/a1.jpg","styling/accessories/a2.jpg"]

    # ================= MALE =================
    else:

        # 👟 FOOTWEAR
        if occasion == "party":
            footwear = "Formal leather shoes"
            foot_imgs = ["styling/footwear/mformal1.jpg","styling/footwear/mformal2.jpg"]
        else:
            footwear = "Sneakers"
            foot_imgs = ["styling/footwear/msneaker1.jpg","styling/footwear/msneaker2.jpg"]

        # 💇 HAIR
        hairstyle = "Textured modern cut"
        hair_imgs = ["styling/hairstyle/mhair1.jpg","styling/hairstyle/mhair2.jpg"]

        # ⌚ ACCESSORIES
        accessories = "Watch + sunglasses"
        acc_imgs = ["styling/accessories/m1.jpg","styling/accessories/m2.jpg"]

        makeup = "Clean groomed look"
        makeup_imgs = ["styling/makeup/m1.jpg"]

    return {
        "color": color,
        "makeup": makeup,
        "makeup_imgs": makeup_imgs,
        "hairstyle": hairstyle,
        "hair_imgs": hair_imgs,
        "footwear": footwear,
        "foot_imgs": foot_imgs,
        "accessories": accessories,
        "acc_imgs": acc_imgs
    }