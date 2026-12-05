import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SAMPLES_DIR = Path(__file__).resolve().parent / "uploads" / "samples"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

def create_synthetic_mri(lesion_type="glioma", filename="sample_glioma.png"):
    """
    Synthesize axial T1/T2-like Brain MRI slice with anatomical brain contour
    and localized focal anomaly (Glioma, Meningioma, Pituitary, Normal).
    """
    size = (384, 384)
    # 1. Dark background
    img = Image.new("L", size, color=8)
    draw = ImageDraw.Draw(img)

    # 2. Skull oval contour
    draw.ellipse((40, 30, 344, 354), fill=110, outline=190, width=4)
    # Inner brain parenchyma
    draw.ellipse((50, 40, 334, 344), fill=75)

    # 3. Interhemispheric fissure (midline)
    draw.line((192, 45, 192, 339), fill=35, width=2)

    # 4. Lateral ventricles
    draw.ellipse((145, 150, 180, 230), fill=20)
    draw.ellipse((204, 150, 239, 230), fill=20)

    # 5. Add lesion based on class
    if lesion_type == "glioma":
        # Infiltrative hyper-intense mass in right parietal-frontal region with asymmetry
        draw.ellipse((215, 110, 290, 185), fill=210)
        draw.ellipse((230, 125, 275, 170), fill=245)
    elif lesion_type == "meningioma":
        # Extra-axial dural-based mass along the convexity
        draw.ellipse((60, 130, 130, 200), fill=225)
    elif lesion_type == "pituitary":
        # Sellar mass in lower central zone
        draw.ellipse((170, 230, 214, 275), fill=235)
    # "normal" leaves symmetrical brain without focal mass

    # Smooth blur to simulate biological tissue & scanner point-spread function
    blurred = img.filter(ImageFilter.GaussianBlur(radius=2.5))
    
    # Add scanner Gaussian noise
    arr = np.array(blurred, dtype=np.float32)
    noise = np.random.normal(0, 4.0, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    final_img = Image.fromarray(arr).convert("RGB")
    
    out_path = SAMPLES_DIR / filename
    final_img.save(out_path)
    print(f"[Sample Generator] Created: {out_path.name}")
    return str(out_path)

def create_synthetic_burn(degree="second_degree", filename="sample_burn.png"):
    size = (384, 384)
    # Skin tone background
    arr = np.ones((size[1], size[0], 3), dtype=np.uint8)
    arr[:, :] = [215, 180, 155]  # healthy dermal tone
    
    img = Image.fromarray(arr)
    draw = ImageDraw.Draw(img)
    
    if degree == "first_degree":
        # Erythema zone
        draw.ellipse((110, 110, 274, 274), fill=(235, 75, 75))
    elif degree == "second_degree":
        # Erythema + serous yellow blister
        draw.ellipse((90, 90, 294, 294), fill=(225, 50, 50))
        draw.ellipse((150, 150, 234, 234), fill=(240, 215, 95))
    elif degree == "third_degree":
        # Charred necrotic dark eschar
        draw.ellipse((80, 80, 304, 304), fill=(180, 40, 40))
        draw.ellipse((130, 130, 254, 254), fill=(45, 30, 30))
        
    blurred = img.filter(ImageFilter.GaussianBlur(radius=5.0))
    out_path = SAMPLES_DIR / filename
    blurred.save(out_path)
    print(f"[Sample Generator] Created: {out_path.name}")
    return str(out_path)

if __name__ == "__main__":
    create_synthetic_mri("glioma", "mri_glioma_case.png")
    create_synthetic_mri("meningioma", "mri_meningioma_case.png")
    create_synthetic_mri("pituitary", "mri_pituitary_case.png")
    create_synthetic_mri("normal", "mri_normal_case.png")
    create_synthetic_burn("second_degree", "burn_second_degree.png")
    create_synthetic_burn("third_degree", "burn_third_degree.png")
