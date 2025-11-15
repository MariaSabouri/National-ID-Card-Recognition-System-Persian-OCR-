import json
# inspiring from https://www.geeksforgeeks.org/dsa/interval-tree/
#  
# C++ Program to implement Interval Tree
# Structure to represent an interval
class Interval:
    def __init__(self, low, high, word, x_max, x_min, conf, line_num = None):
        self.line_num = line_num
        self.x_max = x_max
        self.x_min = x_min
        self.conf = conf
        self.word = word
        self.low = low
        self.high = high

# Structure to represent a node in Interval Search Tree
class Node:
    def __init__(self, i):
        self.i = i  
        self.max = i.high
        self.left = None
        self.right = None

# A utility function to create a new Interval Search Tree Node
def newNode(i):
    temp = Node(Interval(i.low, i.high,i.word,i.x_max,i.x_min,i.conf,i.line_num))
    return temp

# A utility function to insert a new Interval Search Tree Node
# This is similar to BST Insert.  Here the low value of interval
# is used tomaintain BST property
def insert(root, i):
    
    # Base case: Tree is empty, new node becomes root
    if root is None:
        return newNode(i)
        
    # Get low value of interval at root
    l = root.i.low
    
    # If root's low value is smaller, 
    # then new interval goes to left subtree
    if i.low < l:
        root.left = insert(root.left, i)
        
    # Else, new node goes to right subtree.
    else:
        root.right = insert(root.right, i)
        
    # Update the max value of this ancestor if needed
    if root.max < i.high:
        root.max = i.high

    return root

# A utility function to check if given two intervals overlap
def isOverlapping(i1, i2):
    if i1.low <= i2.high and i2.low <= i1.high:
        return True
    return False

# The main function that searches a given 
# interval i in a given Interval Tree.
def overlapSearch(root, i):
    
    # Base Case, tree is empty
    if root is None:
        return None
        
    # If given interval overlaps with root
    if isOverlapping(root.i, i):
        return root.i
        
    # If left child of root is present and max of left child is
    # greater than or equal to given interval, then i may
    # overlap with an interval is left subtree
    if root.left is not None and root.left.max >= i.low:
        return overlapSearch(root.left, i)
        
    # Else interval can only overlap with right subtree
    return overlapSearch(root.right, i)

def inorder(i,keys, root, info ,Jsons):
    if root is None:
        return Jsons
    inorder(i,keys, root.left, info ,Jsons)
    value = ""
    min_conf = 1
    """
    top_left_x , top_left_y -> should be minimum
    bottom_right_x , bottom_right_y -> should be maximum
    """
    min_x_min = None
    max_x_max = None
    min_low = None
    max_high = None
    for item in info[root.i.line_num]:
        print("item: "+ str(item.line_num)+ " " + str(item.word) + " " + str(item.x_min))
        # if i[0] == 0 or i[0] == 3 or i[0] == 5:
        if min_x_min or max_x_max or min_low or max_high == None:
            min_x_min = item.x_min
            max_x_max = item.x_max
            min_low = item.low
            max_high = item.high
        else:
            if item.x_min < min_x_min:
                min_x_min = item.x_min
            if item.x_max > max_x_max:
                max_x_max = item.x_max
            if item.low < min_low:
                min_low = item.low
            if item.high > max_high:
                max_high = item.high


        value += item.word + "" 
        if item.conf < min_conf:
            min_conf = item.conf
    print(f" item is {item.line_num}. we are in word {value}")
    Jsons[0][keys[i[0]]] = value
    Jsons[1][keys[i[0]]] = min_conf
    # if i[0] == 0 or i[0] == 3 or i[0] == 5:
    Jsons[2][keys[i[0]]] = {"top_left_x":min_x_min,"top_left_y":min_low,"bottom_right_x":max_x_max,"bottom_right_y":max_high}    
#     print(f"{Json} for {i[0]}")
    i[0] += 1
    if i[0] == 6:
#         print(f"json is {Json[0]}")
        return Jsons
    inorder(i,keys, root.right, info ,Jsons)

    return Jsons[0], Jsons[1], Jsons[2]

# def split_to_chars(box, n_chars):
#     """
#     box: [x_min, x_max, y_min, y_max]  (detected word bounding box)
#     n_chars: estimated number of characters in box
#     """
#     x_min, x_max, y_min, y_max = box
#     width = x_max - x_min
#     char_width = width / n_chars
    
#     char_boxes = []
#     for i in range(n_chars):
#         x0 = int(x_min + i * char_width)
#         x1 = int(x_min + (i+1) * char_width)
#         char_boxes.append([x0, x1, y_min, y_max])
#     return char_boxes

# test part
def main():
    ints = [Interval(30, 40,"CS",60,30,0.8), Interval(15, 20,"salam",1,0,0.6), Interval(10, 29,"Maria",2,0,0.7), Interval(17, 19,"Sabouri",3,1,0.5),
            Interval(5, 20,"Dodaran",4,1,1), Interval(12, 15,"Auriga",5,2,0.9)]
    n = len(ints)
    
    keys = ["card_id", "first_name"]
    
    info = {}      
    root = None
    for i in range(n):
        res = overlapSearch(root, ints[i])
        if res is None:
          root = insert(root, ints[i])
          info[ints[i].low] = [ints[i]]
        else:
          info[res.low].append(ints[i])

    for lst in info.values():
        lst.sort(key=lambda obj: obj.x_max)

    json_text = inorder([0], keys, root, info ,[{},{},{}])
    print(json_text)

#     with open("mydata.json", "w") as f:
#         json.dump(json_text, f, indent=4)

#     for lst in info.values():
#         print("next list: ", end=' ')
#         for i in lst:
#             print(i.x, end=' ')
#         print()
    

    
# if __name__ == "__main__":
#     main()