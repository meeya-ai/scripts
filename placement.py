import cv2
import numpy as np
import matplotlib.pyplot as plt
import json
import os
from PIL import Image


def extract_asset_placement(keyframe_path, asset_path, colored_input=True):
    # Toggle between RGB and Grayscale input

    # Define file paths
    keyframe_name = keyframe_path.split("/")[-1].split(".")[0]
    asset_name = asset_path.split("/")[-1].split(".")[0]

    # Load images based on colored_input
    if colored_input:
        print("Loading images in RGB mode")
        keyframe = cv2.cvtColor(cv2.imread(keyframe_path), cv2.COLOR_BGR2RGB)
        asset = cv2.cvtColor(cv2.imread(asset_path), cv2.COLOR_BGR2RGB)
        keyframe_float = np.float32(keyframe)
        asset_float = np.float32(asset)
    else:
        print("Loading images in Grayscale mode")
        keyframe = cv2.imread(keyframe_path, cv2.IMREAD_GRAYSCALE)
        asset = cv2.imread(asset_path, cv2.IMREAD_GRAYSCALE)

    # Initialize SIFT detector
    print("Initializing SIFT detector")
    sift = cv2.SIFT_create()

    # Detect keypoints and compute descriptors
    print("Generating SIFT features")
    keypoints_asset, descriptors_asset = sift.detectAndCompute(asset, None)
    keypoints_keyframe, descriptors_keyframe = sift.detectAndCompute(keyframe, None)

    # Use FLANN-based matcher
    print("Matching features using FLANN")
    FLANN_INDEX_KDTREE = 1
    index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
    search_params = dict(checks=50)

    flann = cv2.FlannBasedMatcher(index_params, search_params)
    matches = flann.knnMatch(descriptors_asset, descriptors_keyframe, k=2)

    # Apply Lowe’s ratio test
    print("Applying Lowe's ratio test")
    good_matches = []
    for m, n in matches:
        if m.distance < 0.7 * n.distance:
            good_matches.append(m)

    # Process matches if sufficient
    if len(good_matches) > 4:
        print(f"{len(good_matches)} good matches found, proceeding with homography calculation")
        
        src_pts = np.float32([keypoints_asset[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
        dst_pts = np.float32([keypoints_keyframe[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

        # Compute Homography
        M, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)

        # Get asset dimensions
        h, w = asset.shape[:2]

        # Define corners of asset and transform using homography matrix
        corners = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
        transformed_corners = cv2.perspectiveTransform(corners, M)

        # Compute center coordinate of detected asset
        center_x = np.mean(transformed_corners[:, 0, 0])
        center_y = np.mean(transformed_corners[:, 0, 1])
        detected_center = (int(center_x), int(center_y))

        # Extract scaling and rotation from Homography matrix
        scale_x = np.linalg.norm(M[:, 0])  # Scale factor in x-direction
        scale_y = np.linalg.norm(M[:, 1])  # Scale factor in y-direction
        scaling_factor = (scale_x + scale_y) / 2  # Average scale factor

        # Compute rotation angle (in degrees)
        rotation_rad = np.arctan2(M[1, 0], M[0, 0])  # Extract rotation from M
        rotation_deg = np.degrees(rotation_rad)

        # Draw bounding box and center on keyframe
        print("Drawing results on the keyframe")
        print(f"Shape of keyframe: {keyframe.shape}")
        keyframe_with_bbox = keyframe.copy()
        transformed_corners = transformed_corners.astype(int)

        # Draw detected asset boundary
        cv2.polylines(keyframe_with_bbox, [transformed_corners.reshape(-1, 2)], True, (0, 255, 0), 3)

        # Draw center point
        if colored_input:
            cv2.circle(keyframe_with_bbox, detected_center, 5, (255, 0, 0), -1)  # Red for RGB
        else:
            cv2.circle(keyframe_with_bbox, detected_center, 5, (255), -1)  # White for grayscale

        # Display result
        plt.figure(figsize=(10, 6))
        plt.imshow(keyframe_with_bbox, cmap= 'gray' if not colored_input else None)
        plt.title(f"Detected Asset Center: {detected_center}")
        plt.axis("off")
        plt.savefig(f"scripts/output/log_{keyframe_name}_{asset_name}.png")
        # if colored_input:
        #     plt.savefig(f"output/SIFT_{keyframe_name}_{asset_name}_colored.png")
        # else:
        #     plt.savefig(f"output/SIFT_{keyframe_name}_{asset_name}_grayscale.png")
        plt.show()

        # Print results
        print("Detected Asset Center:", detected_center)
        print("Scaling Factor:", scaling_factor)
        print("Rotation (degrees):", rotation_deg)

        # store these in a json file
        result = {
            "center": detected_center,
            "scale": scaling_factor,
            "rotation": rotation_deg
        }
        if colored_input:
            json.dump(result, open(f"scripts/output/log_{keyframe_name}_{asset_name}.json", "w"))
        else:
            json.dump(result, open(f"scripts/output/log_{keyframe_name}_{asset_name}.json", "w"))
        return result
    else:
        print("No sufficient matches found.")
    return None

def rewrite_json(json_path):
    with open(json_path, "r") as file:
        data = json.load(file)
    
    assets = []
    for asset_group in data["asset_groups"]:
        keyframe_path = asset_group["keyframe"]
        for asset in asset_group["assets"]:
            # TODO: change this to read phasor asset file
            asset_path = asset["path"]
            out_asset = asset.copy()

            # Get image dimensions
            img = cv2.imread(asset_path, cv2.IMREAD_UNCHANGED)
            if img is not None:
                h, w = img.shape[:2]
                out_asset["dimension"] = f"{w}x{h}"
            
            # Get detected placement
            initialization = extract_asset_placement(keyframe_path, asset_path)
            
            if initialization:
                out_asset["center"] = str(initialization["center"])
                # round the scale and rotation to 2 decimal places
                out_asset["scale"] = str(round(initialization["scale"], 2))
                out_asset["rotation"] = str(round(initialization["rotation"], 2))

            else:
                out_asset["center"] = "N/A"
                out_asset["scale"] = "N/A"
                out_asset["rotation"] = "N/A"
            print(out_asset)
            assets.append(out_asset)
    data["assets"] = assets
    del data["asset_groups"]
    output_path = json_path.replace(".json", "_updated.json")
    with open(output_path, "w") as file:
        json.dump(data, file, indent=2)
    
    print(f"Updated JSON file: {output_path}")

def rotate_image(image_path, angle):
    """
    Rotates an image by a given angle and saves it as {filename}_rotated.{extension}.

    :param image_path: Path to the input image file.
    :param angle: Angle in degrees to rotate the image.
    :return: Path to the rotated image.
    """
    # Open the image
    img = Image.open(image_path)

    # Rotate the image (expand=True ensures the whole image fits)
    rotated_img = img.rotate(angle, expand=True)

    # Extract filename and extension
    filename, ext = os.path.splitext(image_path)
    output_path = f"{filename}_rotated{ext}"

    # Save the rotated image
    rotated_img.save(output_path)

    print(f"Rotated image saved at: {output_path}")
    return output_path

def main():
    # rewrite a JSON file
    json_path = "scripts/spec_content_scene1.json"
    rewrite_json(json_path)

    ## asset placement for a folder
    # keyframe_path = "asset-placement/organized_assets/shot_5/shot_5.png"
    # asset_dir = "asset-placement/organized_assets/shot_5"
    # for file in os.listdir(asset_dir):
    #     if file.endswith(".png"):
    #         print(f"Processing {file}")
    #         asset_path = os.path.join(asset_dir, file)
    #         extract_asset_placement(keyframe_path, asset_path, colored_input=True)
    #         extract_asset_placement(keyframe_path, asset_path, colored_input=False)

    ## asset placement for a single asset
    # keyframe_path = "asset-placement/organized_assets/keyframes-15/1.png"
    # asset_path = "asset-placement/organized_assets/shot_1/shot_1.png"
    # extract_asset_placement(keyframe_path, asset_path, colored_input=True)


if __name__ == "__main__":
    main()