__author__ = 'mkv-aql'

list1 = [1, 2, 3, 4, 5]
list2 = [6, 7, 8, 9, 10]
list3 = list1.copy()
list4 = list2.copy()
list5 = [['a', 1], ['b', 2], ['c', 3], ['d', 4], ['e', 5]]

list_test = list1 + list2
print(list_test) # [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

list1.append(list2)
print(list1)

list_test = list1.extend(list2)
print(list_test) # None

empty_list_test = []

empty_list_test.append(list1)
print(empty_list_test) # [[1, 2, 3, 4, 5]]

list5.append(['f', 6])
print(list5) # [['a', 1], ['b', 2], ['c', 3], ['d', 4], ['e', 5], [['f'], 6]]
