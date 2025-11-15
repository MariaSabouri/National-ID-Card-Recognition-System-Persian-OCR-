import re

def clean_text(text: str, allowed_chars: str) -> str:
    pattern = f"[^{re.escape(allowed_chars)}]" 
    return re.sub(pattern, "", text)

def correct_digits_recognition(arabic, best_accuracy):
    for item in arabic:
          arabic[item] = clean_text(arabic[item],"۰۱۲۳۴۵۶۷۸۹/")
          best_accuracy[item] = clean_text(best_accuracy[item], "۰۱۲۳۴۵۶۷۸۹/")
          print(f"{item}    {arabic[item]}      {best_accuracy[item]}         {len(arabic[item])}           {len(best_accuracy[item])}")

          if len(arabic[item]) == len(best_accuracy[item]):
                    arabic_chars = list(arabic[item])  
                    for i in range(len(arabic_chars)):
                              if arabic_chars[i] == "۵" and best_accuracy[item][i] == "۰":
                                        arabic_chars[i] = "۰"
                    arabic[item] = "".join(arabic_chars)  

                    if item == "0" and len(arabic[item]) == 9 and arabic[item][0] == "۰" and arabic[item][1] != "۰":
                              arabic["0"] = "۰" + arabic["0"]
                        #       print(item,"hi1","adding: ","۰")
                    elif len(arabic[item]) == 9 and arabic[item][0] != "۱":
                              arabic[item] = "۱" + arabic[item]
                        #       print(item,"hi2","adding ","۱")
          else:
                    if item == "0":
                              pass
                    else:
                              if len(arabic[item]) == 9 and len(best_accuracy[item]) == 10 and arabic[item][0] != "۱":
                                        arabic[item]  = "۱" + arabic[item]
                                        arabic_chars = list(arabic[item])  
                                        for i in range(len(arabic_chars)):
                                                  if arabic_chars[i] == "۵" and best_accuracy[item][i] == "۰":
                                                            arabic_chars[i] = "۰"
                                        arabic[item] = "".join(arabic_chars) 
                              elif len(arabic[item]) == 10 and len(best_accuracy[item]) == 9 and best_accuracy[item][0] != "۱":
                                        best_accuracy[item] = "۱" + best_accuracy[item]
                                        arabic_chars = list(arabic[item])  
                                        for i in range(len(arabic_chars)):
                                                  if arabic_chars[i] == "۵" and best_accuracy[item][i] == "۰":
                                                            arabic_chars[i] = "۰"
                                        arabic[item] = "".join(arabic_chars) 
                              else:
                                        parts_arabic = [p for p in arabic[item].split("/") if p]
                                        parts_best = [p for p in best_accuracy[item].split("/") if p]
                                        if len(parts_arabic) == 3 and len(parts_best) == 3 and len(parts_arabic[2]) < 2 and len(parts_best[2]) == 2:
                                                parts_arabic[2] = parts_best[2]
                                        if len(parts_arabic) == 3 and parts_arabic[1] == "۱۵":
                                                parts_arabic[1] = "۱۰"
                                        elif len(parts_arabic) == 3 and (parts_arabic[1] == "۵۰" or parts_arabic[1] == "۵۱" or parts_arabic[1] == "۵۲"
                                                                         or parts_arabic[1] == "۵۳" or parts_arabic[1] == "۵۴" or parts_arabic[1] == "۵۵" or parts_arabic[1] == "۵۶" or parts_arabic[1] == "۵۷" or parts_arabic[1] == "۵۸" or parts_arabic[1] == "۵۹"):
                                                parts_arabic[1] = "۰" + parts_arabic[1][1]
                                        arabic[item] = "/".join(parts_arabic)
                                  
    return arabic["0"], arabic["1"], arabic["2"]