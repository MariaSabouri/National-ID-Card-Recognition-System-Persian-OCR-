import cv2 as cv
import numpy as np
import math
import easyocr
import interval_text as inter
import exception
import json
import config_globalVariables as c_g 
import correct_digits_recog 

image_scale = (510, 522)    #(width,height)
reader = easyocr.Reader(
    ['fa'], auxiliary_recog_network = True,
    # user_network_directory='/card_id/.EasyOCR/user_network/',
    # model_storage_directory='/card_id/.EasyOCR/model/'
)
# reader = easyocr.Reader(['fa'],auxiliary_recog_network = True) 


def find_image_corners(img_for_show, polygon):
    rect = cv.minAreaRect(polygon)
    box = np.intp(cv.boxPoints(rect)) 
    arg_red_points = []
    refined_red_points = []

    for i in range(len(box)):
        closest_index= None
        closest_segmentation_point = None

        closest_index = np.argmin(np.linalg.norm(polygon - box[i], axis=1))
        closest_segmentation_point = polygon[closest_index]

        if closest_index is not None:
            arg_red_points.append(closest_index)
        if closest_segmentation_point is not None:
            refined_red_points.append(closest_segmentation_point)

    sorted_arg_red_points = sorted(arg_red_points)

    fit_line_coef = 0.90

    try:

        delta_A = int(fit_line_coef * abs(sorted_arg_red_points[1] - sorted_arg_red_points[0] + 1))
        delta_B = int(fit_line_coef * abs(sorted_arg_red_points[2] - sorted_arg_red_points[1] + 1)) 
        delta_C = int(fit_line_coef * abs(sorted_arg_red_points[3] - sorted_arg_red_points[2] + 1))
        delta_D = int(fit_line_coef * abs(sorted_arg_red_points[0] + 1 + len(polygon) - sorted_arg_red_points[3]))


        line_A = [vx_A, vy_A, x0_A, y0_A] = cv.fitLine(extract_segment(polygon,sorted_arg_red_points[0],sorted_arg_red_points[1],delta_A), cv.DIST_L2, 0, 0.01, 0.01)
        line_A = [vx_A, vy_A, x0_A, y0_A] = are_lines_similar_to_points(polygon[arg_red_points[0]],polygon[arg_red_points[1]],line_A)

        line_B = cv.fitLine(extract_segment(polygon,sorted_arg_red_points[1],sorted_arg_red_points[2],delta_B), cv.DIST_L2, 0, 0.01, 0.01)
        line_B = [vx_B, vy_B, x0_B, y0_B] = are_lines_similar_to_points(polygon[arg_red_points[1]],polygon[arg_red_points[2]],line_B)
        
        line_C = cv.fitLine(extract_segment(polygon,sorted_arg_red_points[2],sorted_arg_red_points[3],delta_C), cv.DIST_L2, 0, 0.01, 0.01)
        line_C = [vx_C, vy_C, x0_C, y0_C] = are_lines_similar_to_points(polygon[arg_red_points[2]],polygon[arg_red_points[3]],line_C) 
        
        pts = np.concatenate([polygon[0:sorted_arg_red_points[0] + 1],polygon[sorted_arg_red_points[3]:]])
        line_D = cv.fitLine(extract_segment(pts,0,len(pts)-1,delta_D), cv.DIST_L2, 0, 0.01, 0.01)
        line_D = [vx_D, vy_D, x0_D, y0_D] = are_lines_similar_to_points(polygon[arg_red_points[0]],polygon[arg_red_points[3]],line_D)
        

        pt1_A = (int(x0_A - vx_A * 1000), int(y0_A - vy_A * 1000))
        pt2_A = (int(x0_A + vx_A * 1000), int(y0_A + vy_A * 1000))

        pt1_B = (int(x0_B - vx_B * 1000), int(y0_B - vy_B * 1000))
        pt2_B = (int(x0_B + vx_B * 1000), int(y0_B + vy_B * 1000))

        pt1_C = (int(x0_C - vx_C * 1000), int(y0_C - vy_C * 1000))
        pt2_C = (int(x0_C + vx_C * 1000), int(y0_C + vy_C * 1000))

        pt1_D = (int(x0_D - vx_D * 1000), int(y0_D - vy_D * 1000))
        pt2_D = (int(x0_D + vx_D * 1000), int(y0_D + vy_D * 1000))


        pt_AB = intersection(line_A, line_B)
        pt_BC = intersection(line_B, line_C)
        pt_CD = intersection(line_C, line_D)
        pt_DA = intersection(line_D, line_A)


        if pt_AB is None or pt_BC is None or pt_CD is None or pt_DA is None:
            print("Skipping due to invalid intersection")
        corners = [pt_AB, pt_BC, pt_CD, pt_DA]
        
        
        #debug_mode
        if c_g.debug_mode_utilities == True:

            cv.circle(img_for_show, tuple(polygon[arg_red_points[0]]), 8, (180, 152,189), -1) 
            cv.circle(img_for_show, tuple(polygon[arg_red_points[1]]), 8, (180, 152, 189), -1) 
            cv.circle(img_for_show, tuple(polygon[arg_red_points[2]]), 8, (180, 152, 189), -1) 
            cv.circle(img_for_show, tuple(polygon[arg_red_points[3]]), 8, (180, 152, 189), -1) 

            cv.line(img_for_show, pt1_A, pt2_A, (0, 255, 255), 2)
            cv.line(img_for_show, pt1_B, pt2_B, (0, 255, 255), 2)
            cv.line(img_for_show, pt1_C, pt2_C, (0, 255, 255), 2)
            cv.line(img_for_show, pt1_D, pt2_D, (0, 255, 255), 2)

            for point in corners:
                cv.circle(img_for_show, tuple(point.astype(int)), 8, (0, 0, 255), -1) 

            for point in polygon:
                    cv.circle(img_for_show, tuple(point), 2, (255, 0, 0), -1)
        
            cv.polylines(img_for_show, [box], isClosed=True, color=(0, 255, 0), thickness=3)

        return refined_red_points, corners, img_for_show
    except Exception as e:
        # print("Error in find_image_corners:", e)
        raise exception.ID_Card_Error("Card edges are not clearly detectable.", "false")


def extract_segment(polygon, idx1, idx2,sample_nummber):
    polygon = np.squeeze(polygon)  # Just in case shape is (N, 1, 2)
    N = len(polygon)

    if idx1 <= idx2:
        segment = polygon[idx1:idx2 + 1]
    else:
        segment = np.concatenate((polygon[idx1:], polygon[:idx2 + 1]), axis=0)

    indices = np.linspace(0, len(segment) - 1, sample_nummber, dtype=int)
    result = segment[indices]

    return result


def are_lines_similar_to_points(pt1_orig, pt2_orig, fitted_line, angle_thresh_deg=15):

    pts = np.array([pt1_orig, pt2_orig], dtype=np.float32)
    line1 = cv.fitLine(pts, cv.DIST_L2, 0, 0.01, 0.01) 
    line2 = fitted_line
    vx1, vy1 = float(line1[0]), float(line1[1])
    vx2, vy2 = float(line2[0]), float(line2[1])
    

    vec1 = np.array([vx1, vy1])
    vec2 = np.array([vx2, vy2])
    vec1 /= np.linalg.norm(vec1)
    vec2 /= np.linalg.norm(vec2)

    dot = np.clip(np.dot(vec1, vec2), -1.0, 1.0)
    angle_rad = np.arccos(dot)
    angle_deg = np.degrees(angle_rad)

    if angle_deg > angle_thresh_deg:
        return line1
    else:
        return line2



def intersection(line1, line2):
    vx1, vy1, x1, y1 = line1
    vx2, vy2, x2, y2 = line2

    vx1 = float(vx1)
    vy1 = float(vy1)
    x1 = float(x1)
    y1 = float(y1)

    vx2 = float(vx2)
    vy2 = float(vy2)
    x2 = float(x2)
    y2 = float(y2)

    # Solve:
    # x1 + t1*vx1 = x2 + t2*vx2
    # y1 + t1*vy1 = y2 + t2*vy2

    A = np.array([[vx1, -vx2], [vy1, -vy2]], dtype=np.float32)
    b = np.array([x2 - x1, y2 - y1], dtype=np.float32)

    if np.linalg.matrix_rank(A) < 2 == False:
        return None

    t = np.linalg.solve(A, b)

    intersection = np.array([int(x1 + t[0] * vx1), int(y1 + t[0] * vy1)])
    return intersection


def rescaleFrame(frame):
    width = int(1100)
    height = int(900)
    dimentions = (width , height)
    return cv.resize(frame,dimentions, interpolation=cv.INTER_AREA)  


def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    diff = np.diff(pts, axis=1)
    
    rect[0] = pts[np.argmin(s)]   # top-left
    rect[1] = pts[np.argmin(diff)]  # top-right
    rect[2] = pts[np.argmax(s)]   # bottom-right
    rect[3] = pts[np.argmax(diff)]  # bottom-left
    return rect


def four_point_transform(image, pts):
    rect = order_points(pts)
    (tl, tr, br, bl) = rect
  
    widthA = np.linalg.norm(br - bl)
    widthB = np.linalg.norm(tr - tl)
    maxWidth = int(max(widthA, widthB))

    heightA = np.linalg.norm(tr - br)
    heightB = np.linalg.norm(tl - bl)
    maxHeight = int(max(heightA, heightB))

    dst = np.array([
        [0, 0],
        [maxWidth - 1, 0],
        [maxWidth - 1, maxHeight - 1],
        [0, maxHeight - 1]], dtype="float32")

    M = cv.getPerspectiveTransform(rect, dst)
    warped = cv.warpPerspective(image, M, (maxWidth, maxHeight))
    # print("width and Height: ",maxWidth," ",maxHeight)

    return warped


def white_balance(img):
    result = img.copy().astype(np.float32)

    avg_b = np.mean(result[:, :, 0])
    avg_g = np.mean(result[:, :, 1])
    avg_r = np.mean(result[:, :, 2])

    avg_gray = (avg_b + avg_g + avg_r) / 3

    result[:, :, 0] *= avg_gray / avg_b
    result[:, :, 1] *= avg_gray / avg_g
    result[:, :, 2] *= avg_gray / avg_r

    result = np.clip(result, 0, 255).astype(np.uint8)
    return result


def light_balance(img):
    new_image = np.zeros(img.shape, img.dtype)
    alpha = 1.5 # Contrast control (1.0-3.0)
    beta = 1.5  # Brightness control (0-100)
    for y in range(img.shape[0]):
        for x in range(img.shape[1]):
            for c in range(img.shape[2]):
                new_image[y,x,c] = np.clip(alpha*img[y,x,c] + beta, 0, 255)
    return new_image

def get_each_line_image(image):
    box_coor = reader.detect_text(image)    # x_min, x_max, y_min, y_max, 0.5*(y_min+y_max), y_max-y_min
    print(box_coor)
    

def get_Text1(image):
    height, width = image.shape[:2]
    enhanced_image_to_show = np.zeros((height, width, 3), dtype=np.uint8)
    base_thresh = 120    #90
    max_thresh = 160
    step = 10
    for thresh in range(base_thresh, max_thresh, step):   
    # for max_thresh in range(base_thresh, 120, 5):   
            enhanced_image_to_show = enhance_image_with_black_filter(image, thresh)
            big_text_result = reader.readtext(enhanced_image_to_show)
            res = extract_text(big_text_result, enhanced_image_to_show)
            if res == None:
                if thresh == max_thresh - step:
                    raise exception.ID_Card_Error("Unable to read text from the image.", False)
            else:
                json_text, text_confidence, detect_corners, best_accuracy_info = res
                thresh += step
                return get_Text2(json_text, text_confidence, detect_corners, best_accuracy_info, thresh, max_thresh, step)


def get_Text2(image, json_text_base, text_confidence_base, detected_corners_base, best_accuracy_info_base, thresh_base, max_thresh, step):
    for line in detected_corners_base:
        for thresh in range(thresh_base, max_thresh, step):
            cropped = image[detected_corners_base[line]["top_left_y"]:detected_corners_base[line]["bottom_right_y"],detected_corners_base[line]["top_left_x"]-10:detected_corners_base[line]["bottom_right_x"]+10]
            crop_height, crop_width = cropped.shape[:2]
            temp_image = np.zeros((crop_height, crop_width, 3), dtype=np.uint8)
            temp_image = enhance_image_with_black_filter(cropped, thresh)
            recog = reader.recognize_text(temp_image)
    pass

def get_Text(image):
    height, width = image.shape[:2]
    enhanced_image_to_show = np.zeros((height, width, 3), dtype=np.uint8)
    temp_image = np.zeros((height, width, 3), dtype=np.uint8) 
    base_thresh = 90  #90
    # for max_thresh in range(base_thresh, 160, 10):   
    for max_thresh in range(base_thresh, 120, 5):   
        if max_thresh == base_thresh:
            enhanced_image_to_show = enhance_image_with_black_filter(image, max_thresh+5)
            big_text_result = reader.readtext(enhanced_image_to_show)
            if big_text_result == []:
                base_thresh = max_thresh + 10    #10
                if base_thresh == 115:
                    raise exception.ID_Card_Error("Unable to read text from the image.", False)
            json_text, text_confidence, digits_corners, best_accuracy_info = extract_text(big_text_result, enhanced_image_to_show)
        else:
            temp_image = enhance_image_with_black_filter(image, max_thresh)
            temp_big_text = reader.readtext(temp_image)
            if temp_big_text != []:
                temp_json_text, temp_text_confidence, digits_corners, temp_best_accuracy_info = extract_text(temp_big_text, enhanced_image_to_show)

                for z in temp_best_accuracy_info:
                    if temp_best_accuracy_info[z]["conf"] > best_accuracy_info[z]["conf"]:
                        best_accuracy_info[z]["conf"] = temp_best_accuracy_info[z]["conf"]
                        best_accuracy_info[z]["value"] = temp_best_accuracy_info[z]["value"]
                    
                for key in text_confidence.keys():
                    if temp_text_confidence[key] > text_confidence[key]:
                        json_text[key] = temp_json_text[key]
                        text_confidence[key] = temp_text_confidence[key]
                    if max_thresh == 120 and text_confidence[key] < 0.5:
                        raise exception.ID_Card_Error("Unable to read text from the image.", False)
    
    for text in big_text_result:
        enhanced_image_to_show = cv.rectangle(enhanced_image_to_show, tuple(map(int, text[0][0])), tuple(map(int, text[0][2])), (255, 0, 0), 1)
    # for item in digits_corners:
    #     diff = int(((digits_corners[item]["bottom_right_x"] - digits_corners[item]["top_left_x"]) * 1.5) / 2)
    #     mean = int((digits_corners[item]["bottom_right_x"] + digits_corners[item]["top_left_x"]) / 2)
    #     enhanced_image_to_show = cv.rectangle(
    #         enhanced_image_to_show,
    #         (mean - diff, digits_corners[item]["top_left_y"]),
    #         (mean + diff, digits_corners[item]["bottom_right_y"]),
    #         (0, 255, 0),
    #         1
    #     )

    # return big_text_result, json_text, text_confidence, digits_corners,enhanced_image_to_show, best_accuracy_info
    arabic_pth_txt = {"0":json_text["card_id"],"1": json_text["date_of_birth"],"2": json_text["expiration_date"]}
    best_accuracy_pth_txt = {"0": best_accuracy_info[0]["value"], "1": best_accuracy_info[3]["value"], "2": best_accuracy_info[5]["value"]}
    json_text["card_id"], json_text["date_of_birth"], json_text["expiration_date"] = correct_digits_recog.correct_digits_recognition(arabic_pth_txt,best_accuracy_pth_txt)
    return json_text, enhanced_image_to_show

def enhance_image_with_black_filter(image, max_thresh = 70):
    lab = cv.cvtColor(image, cv.COLOR_BGR2LAB)
    L, A, B = cv.split(lab)
    black_mask = cv.inRange(L, 0, max_thresh) 
    black_text_only = cv.bitwise_and(image, image, mask=black_mask)

    gray_image = cv.cvtColor(black_text_only, cv.COLOR_BGR2GRAY)
    blurred = cv.GaussianBlur(gray_image, (0, 0), sigmaX=30, sigmaY=30)
    normalized = cv.divide(gray_image, blurred, scale=255)
    clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_image = clahe.apply(normalized)
    alpha = 0.3
    beta = 0
    darkened_image = cv.convertScaleAbs(enhanced_image, alpha=alpha, beta=beta)
    _, mask = cv.threshold(darkened_image, 50, 255, cv.THRESH_BINARY)
    white_background = np.ones_like(image) * 255
    result = cv.bitwise_and(darkened_image, darkened_image, mask=mask)
    result = cv.cvtColor(result, cv.COLOR_GRAY2BGR)
    white_background = cv.bitwise_and(white_background, white_background, mask=cv.bitwise_not(mask))
    final_result = cv.add(result, white_background)
    
    #cropping
    h, w = image.shape[:2]
    x_start = int(w / 3)
    x_end = int(0.8 * w)
    y_start = int(0.2 * h)
    y_end = int(0.9 * h)

    croped_image = final_result[y_start:y_end,x_start:x_end]
    background_image = np.zeros((image_scale[1], image_scale[0], 3), dtype=np.uint8)
    background_image[:] = 255
    try:
        background_image[:croped_image.shape[0], :croped_image.shape[1]] = croped_image
        # cv.imwrite(f"C:/Users/Maria/Desktop/{max_thresh}.png", background_image)

    except Exception as e:
        print("HIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII")
        raise exception.ID_Card_Error("Unable to read text from the image.", False)
    return background_image


def digits_with_best_accuracy(arr, image):
    bbox = []
    value = ""
    min_conf = 1
    for item in arr:
        # copy_image = image[item.low:item.high,
        #            item.x_min:item.x_max]
        temp = [int(item.x_min),int(item.x_max),int(item.low),int(item.high)]
        bbox.append(temp)
        # result = reader.auxiliary_reader.readtext(copy_image)
        result = reader.auxiliary_reader.recognize_text(image,bbox)
        value += result[0][1]
        if result[0][2] < min_conf:
            min_conf = result[0][2]
    # print(f"/////////////////////////")
    # print(value)
    # print(min_conf)
    # print("/////////////////////////////////////////")
    return {"value":value,"conf":min_conf}


def extract_text(text, image):
    ints = []
    for t in text:
        # print(f"t[0][0][1],t[0][2][1],t[1],t[0][2][0]: {t[0][0][1],t[0][2][1],t[1],t[0][2][0]}")
        ints.append(inter.Interval(t[0][0][1],t[0][2][1],t[1],t[0][2][0],t[0][0][0],t[2]))
    n = len(ints)
    
    keys = c_g.keys
    
    info = {}

    root = None
    line_number = 0
    for i in range(n):
        res = inter.overlapSearch(root, ints[i])
        if res is None:
          ints[i].line_num = line_number
        #   print("LKSJLKSJLSDJKLSDKJL")
        #   print(ints[i].line_num)
        #   print("LKSJLKSJLSDJKLSDKJLSDKJSLKJSLJDLSKJLSKJDL")
          line_number += 1
          info[ints[i].line_num] = [ints[i]]
          root = inter.insert(root, ints[i])
        #   print("root line_num in loop: " + str(root.i.line_num))

        #   print(f"root: {ints[i].word}")
        else:
        #   print("OOOOOO")
        #   print(res.line_num)
        #   print("OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO")
          ints[i].line_num = res.line_num
          info[res.line_num].append(ints[i])
        #   print(f"adjecent: {ints[i].word}")

    if line_number != 6:
        return None

    for lst in info.values():
        lst.sort(key=lambda obj: obj.x_max, reverse=False)
        # for item in lst:
        #     print(item.word,end=" ")
        # print()

    # for i in info:
    #     print("info key: "+str(i))

    # print("root.i.line_num: " + str(root.i.line_num))

    best_accuracy_info = {}
    for j in [0, 3, 5]:
        best_accuracy_info[j] = digits_with_best_accuracy(info[j], image)
    # print("best_accuracy_info: " + str(best_accuracy_info))

    json_text, text_confidence, detect_corners = inter.inorder([0], keys, root, info ,[{"flag":True,"card_id":"","first_name":"","last_name":"","date_of_birth":"","fathers_name":"","expiration_date":""},{},{}])
    # print(json_text)
    print("done!")

    # with open("mydata.json", "w") as f:
    #     json.dump(json_text, f, indent=4)

    return  json_text, text_confidence, detect_corners, best_accuracy_info


