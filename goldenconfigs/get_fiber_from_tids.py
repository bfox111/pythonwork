
import pprint
import requests
import json
import jmespath


# list of fibers was created with get_all_fibers
# if it does not exist, you must run that playbook
# if it hasn't run in a long time, you should probably
# run it again.  Check the date on data/fibers_label_to_id.json

fiber_list = []

with open('/home/bfox/bafworld/mcp/data/fiber_label_to_id.json') as json_file:
    label_to_id_list = json.load(json_file)

# Each tuple has linkLabel and fiber id.  Parse linkLabel into A and Z ends
for i in range(0, len(label_to_id_list)-1, 2):
    print(i)
    print(label_to_id_list[0])
    for foo in label_to_id_list:
        print(foo)
    print(label_to_id_list)
    label = label_to_id_list[i]
    print(label)
    id = label_to_id_list[i+1]
    print(id)
    endpts = label.split(",")
    
    if ((nodeA in endpts[0]) and (rlaA in endpts[0]) and (nodeZ in endpts[1]) and (rlaZ in endpts[1])):
        fiber_list.append(id)
    elif ((nodeA in endpts[1]) and (rlaA in endpts[1]) and (nodeZ in endpts[0]) and (rlaZ in endpts[0])):
        fiber_list.append(id)

print(fiber_list)
