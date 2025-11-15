import cv2 as cv
import numpy as np
from ultralytics import YOLO
import utilities_5 as util
import exception
import config_globalVariables as c_g
import os, time, shutil
import json
import argparse

model = YOLO(r"./YoloOutput/2/best (4).pt")
# model = YOLO(r".\YoloOutput\2\best (4).pt")
# img = cv.imread(r"D:\Maria\Hossein_nematollahi_inret\task1_card_Id\card_detection\data_image\photo_3_2025-05-31_10-58-21.jpg")
# img = cv.imread(r"./data_image/photo_1_2025-05-31_10-58-21.jpg")
# img = cv.imread(r".\data_image\photo_1_2025-05-31_10-58-21.jpg")
# img = cv.imread(r"D:\Maria\Hossein_nematollahi_inret\task1_card_Id\card_detection\data_image\photo_2025-09-27_00-09-12.jpg")
# img = cv.imread(r"D:\Maria\Hossein_nematollahi_inret\task1_card_Id\card_detection\data_image\photo_2_2025-05-31_10-58-21.jpg")

# def reading_from_card(img, output_dir):
def reading_from_card(img):
    print("start detecting")
    try:
        results = model.predict(img, conf=0.5, verbose=False) 
        result = results[0]

        if (result.boxes.conf[0] <= 0.9):
            raise exception.ID_Card_Error(f"No ID card detected in the image.\nconfidence: {result.boxes.conf[0]}","error")
            
        polygon = result.masks.xy[0].astype(np.int32)
        img_for_show = img.copy()        
        corners_default , corners, img_for_show = util.find_image_corners(img_for_show, polygon)
        # for point in polygon:
        #         cv.circle(img_for_show, tuple(point), 10, (255, 0, 0), -1)
        # cv.imshow("Original image",img_for_show)
        if len(corners) == 4:
            cropped = util.four_point_transform(img_for_show, np.array(corners_default).astype(np.int32))
            white_balanced = util.white_balance(cropped)   #for white balance
            light_balanced = util.light_balance(white_balanced) #for light balance
            # util.get_each_line_image(light_balanced)
            # text_result, card_final_text, text_confidence, digits_corners,enhanced_image , best_accuracy_info = util.get_Text(light_balanced)
            card_final_text, enhanced_image= util.get_Text(light_balanced)
            print("extracted card id: ",'\n',card_final_text)

            # with open(output_dir, "w") as f:
            #     json.dump(card_final_text, f, indent=4)

            # if(c_g.debug_mode == True):
            #     img_for_show = util.rescaleFrame(img_for_show)
            #     cv.imshow("Original image",img_for_show)
            #     cv.imshow("white_balanced",white_balanced)
            #     cv.imshow("light_balanced",light_balanced)
            #     cv.imshow("detected card",enhanced_image)
            #     # print("extracted text:",'\n',text_result)
            #     # print("text confidence:",'\n',text_confidence)
            #     # print("digits corners:",'\n',digits_corners)
            #     # print("best_accuracy info: ", "\n",best_accuracy_info)
            #     cv.waitKey(0)

            

        else:
            raise exception.ID_Card_Error("Insufficient corners for warping.","error")
        
    except exception.ID_Card_Error as e:
        print("Custom ID Card Error:", e)
        card_final_text = {i: "" for i in c_g.keys}
        card_final_text["flag"] = e.flag
        print(card_final_text)
        print("end detecting")
        return card_final_text
        # with open(output_dir, "w") as f:
        #     json.dump(card_final_text, f, indent=4)

    # except Exception as e:
    #         print("Unexpected Exception during card processing:", e)
    #         card_final_text = {i: "" for i in c_g.keys}
    #         card_final_text["flag"] = "error"
    #         # with open(output_dir, "w") as f:
    #         #     json.dump(card_final_text, f, indent=4)
    #         print("end detecting")
    #         return card_final_text
    # try:
    #     cv.waitKey(0)
    # except:
    #     pass
    print("end detecting")
    return card_final_text

def parse_arguments():
    """
    Parse the command line arguments of the program.
    """

    parser = argparse.ArgumentParser(
        description="Extract information from an ID card."
    )
    parser.add_argument(
        "--output_dir", type=str, nargs="?", help="The output directory in json format", default="output.json"
    )
    return parser.parse_args()

def main():
    # image_path = os.getenv("IMAGE_PATH", "/app/shared/input.jpg")
    # output_json = os.getenv("OUTPUT_JSON", "/app/shared/result.json")
    SHARED_PATH = os.getenv("SHARED_PATH", "/app/shared")
    if os.path.exists(SHARED_PATH):
        shutil.rmtree(SHARED_PATH)
    os.makedirs(SHARED_PATH, exist_ok=True)
    IMAGE_PATH = os.getenv("IMAGE_PATH", os.path.join(SHARED_PATH, "input.jpg"))
    RESULT_PATH = os.getenv("RESULT_PATH", os.path.join(SHARED_PATH, "result.json"))

    
    # args = parse_arguments()
    # output_json = args.output_dir
    # while True:
    #     image_path = input()
    #     try:
    #         if os.path.isfile(image_path):
    #             print("✅ Path exists and it's a file.")
    #             img = cv.imread(image_path)
    #             reading_from_card(img, output_json)
    #         else: 
    #             raise exception.ID_Card_Error("Path does not exist or it's not a file.","error")
    #     except exception.ID_Card_Error as e:
    #         print("Custom ID Card Error:", e)
    #         card_final_text = {i: "" for i in c_g.keys}
    #         card_final_text["flag"] = e.flag
    #         print(card_final_text)
    #         with open(output_json, "w") as f:
    #             json.dump(card_final_text, f, indent=4)
    try:
        while True:
            if os.path.isfile(IMAGE_PATH):
                print("✅ Found image:", IMAGE_PATH)
                img = cv.imread(IMAGE_PATH)
                if img is None or img.size == 0:
                    time.sleep(1)
                    continue
                reading_from_card(img,RESULT_PATH)
                # print("✅ Result written to", RESULT_PATH)
                os.remove(IMAGE_PATH)  # optional cleanup
            time.sleep(2)
    except KeyboardInterrupt:
        print("🛑 Stopped by user.")

# if __name__ == "__main__":
#     main()




    