import pprint
import requests
import json
import jmespath

# Get token

pp = pprint.PrettyPrinter(indent=2)

auth = { 'username' : 'admin', 'password' : 'adminpw', 'tenant' : 'master'}
url = 'https://10.135.6.91/tron/api/v1/tokens'

more_data = True

# curl --location --request POST 'https://10.135.6.91/tron/api/v1/tokens' \
# --form 'username=admin' \
# --form 'password=adminpw' \
# --form 'tenant=master'

#--set ssl_verify False

# with requests.Session() as s:
#     p = s.post(url, data=auth, verify = False)

#     print("Content: ")
#     print(p.content)

r = requests.post(url, data=auth, verify = False)

print(r.json())
answer = r.json()
print('***  ANSWER  ***', answer)

token = 'bearer ' + answer['token']
print('***  TOKEN  ***', token)

#url = 'https://10.135.6.91/nsi/api/networkConstructs?name=65T-Boston'
url = 'https://10.135.6.91/nsi/api/networkConstructs'
tauth = {'Authorization' : token }

# curl --location --request GET 'https://10.135.6.91/nsi/api/networkConstructs?name=5170' \
# --header 'Authorization: bearer 4431a349b87dd4a04005' \
# --data-raw ''
    
return_dict = {}

while (more_data):

    r = requests.get(url, headers=tauth, verify = False)
    answer = r.json()
    print('***  ANSWER  ***')
    # pp.pprint(answer)

    node_list = answer['data']
    print(len(node_list))

    for node in node_list:
        acc_id = jmespath.search("attributes.accessIdentifier", node)
        type_group = jmespath.search("attributes.typeGroup", node)  # for 6.x
        print("accessIdentifier: ", acc_id)
        print("typeGroup: ", type_group)
        if acc_id == "SHELF-1":
            id = jmespath.search("id", node)
        # elif acc_id == "OSRP0-1-1":
        #     id = jmespath.search("attributes.identifiers[0].networkConstructId", node)
        elif type_group == "PN6x" or type_group == "PN10x":
            id = jmespath.search("id", node)
        else:
            continue
        return_dict.update({jmespath.search("attributes.name", node) : id})

    if 'links' not in answer:
        more_data = False
    elif 'next' not in answer['links']:
        more_data = False
    else:
        url = answer['links']['next']


if return_dict == {}:
    return_dict = {'Unknown' : '-1'}

pp.pprint(return_dict)

#print('***  id  ***', answer[data[0].id])
