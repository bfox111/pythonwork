import pprint
import requests
import json
import jmespath
import os

# Get token

pp = pprint.PrettyPrinter(indent=2)

auth = { 'username' : 'admin', 'password' : 'adminpw', 'tenant' : 'master'}
url = 'https://10.135.6.91/tron/api/v1/tokens'

r = requests.post(url, data=auth, verify = False)

print(r.json())
answer = r.json()
print('***  ANSWER  ***', answer)

token = answer['token']
print('***  TOKEN  ***', token)

"""
Makes the REST calls and gets all the node information (which is returned in 
multiple responses.)  The data is parsed and returned as TID and MCP ID
"""
print("in get_all_tpes")
pp = pprint.PrettyPrinter(indent=2)

more_data = True
url = 'https://10.135.6.91/nsi/api/search/tpes?resourceState=planned%2Cdiscovered%2CplannedAndDiscovered&namedQuery=tpesWithSrlg&content=detail&limit=20&include=srlgs'
btoken = 'bearer ' + token
tauth = {'Authorization' : btoken }


tpes_dict = {}
srlgs_dict = {}
all_srlg_list = []
new_srlgs_list = []
tpes_list = []
no_data = False

with open('/home/bfox/bafworld/mcp/tests/data/id_to_node.json') as json_file:
    id_to_node = json.load(json_file)

# While there are more FREs to process

while (more_data):
    r = requests.get(url, headers=tauth, verify = False)
    answer = r.json()

    tpe_list = answer['data']    # tpe information
    print(len(tpe_list))

    # if no SRLGs defined, remove all files that this routine has created
    if len(tpe_list) == 0:
        if os.path.exists("data/tpe_info_by_id.json"):
            os.remove("data/tpe_info_by_id.json")
        if os.path.exists("data/tpe_info_by_name.json"):
            os.remove("data/tpe_info_by_name.json")
        if os.path.exists("data/srlg_data.json"):
            os.remove("data/srlg_data.json")
        no_data = True
    else:
        srlg_risk_list = answer['included'][0]

        pp.pprint(srlg_risk_list)

        # For each TPE returned

        for tpe in tpe_list:

            print("********* TPE ************")
            pp.pprint(tpe)

            # Check adminState - IP interfaces have an adminState of Enabled
            if 'srlg' not in tpe['attributes']:
                continue
            
            # Get the TPE id
            id = jmespath.search("id", tpe)

            # Get the list of SRLGS on this TPE
            if 'srlg' in tpe['attributes']:
                srlg_list = jmespath.search("attributes.srlg", tpe)

                # First get the new unique SRLGs.  We will use this list
                # to pull data from the includes

                new_srlgs_list = list(set(srlg_list) - set(all_srlg_list))
                # Get information for each new SRLG - should probably do search
                # for the srlg in the new list but oh well
                for srlg_value in new_srlgs_list:
                    srlg_info = [item for item in srlg_risk_list if item.get('id')==srlg_value][0]
                    sub_dict = { "region" : jmespath.search("attributes.Region", srlg_info)}
                    sub_dict.update({ "riskType" : jmespath.search("attributes.riskType", srlg_info)})
                    sub_dict.update({ "riskValue" : jmespath.search("attributes.riskValue", srlg_info)})
                    srlgs_dict.update({ srlg_value : sub_dict})

                #Save all unique SRLG instances
                all_srlg_list = all_srlg_list + new_srlgs_list
            else:
                srlg_list = []

            # Get node and IP interface name
            node = jmespath.search("attributes.identifiers[0].networkConstructId", tpe)
            node_name = id_to_node[node]
            intf_name = jmespath.search("attributes.locations[0].interfaceName", tpe)

            # Save all information for this TPE in dicts

            sub_dict = {"srlgs" : srlg_list}
            sub_dict.update( { "name" : node_name } )
            sub_dict.update( { "interface" : intf_name } )

            tpe_dict = {"id" : id}
            tpe_dict.update({ "values" : sub_dict})
            tpes_list.append(tpe_dict)

    # The SRLG info is also in here - let's pull it out and get
    # details about each SRLG

    if 'links' not in answer:
        more_data = False
    elif 'next' not in answer['links']:
        more_data = False
    else:
        url = answer['links']['next']

# So now I have all the srlg numbers in a list and their risk/region information in a dict.
# Now I need to know what piece of hardware in the network they've been assigned to.
# For that, I need to make another call to MCP.  Then I'm going to take that information and
# add it to the sub dictionary for the SRLG.  Then I'll write it to the file.

for srlg in all_srlg_list:

    url='https://10.135.6.91/ifd/api/srlg/' + srlg + '/assignmentDetails?srlgType=manual,auto'

    r = requests.get(url, headers=tauth, verify = False)
    answer = r.json()

    sub_dict = srlgs_dict[srlg]

    info = answer['data']['assignmentDetails']
    if 'auto' in info:
        rt = jmespath.search("auto.assignedResources[0].resourceType", info)
        id = jmespath.search("auto.assignedResources[0].resourceIds[0]", info)

        if rt == "networkConstructs":
            sub_dict.update ( { "name" : id_to_node[id]})
        elif rt == "equipment":
            name = id.split('::')
            sub_dict.update( { "name" : id_to_node[name[0]] + "::" + name[1]})
    elif 'manual' in info:
        sub_dict.update( { "name" : "Conduit"+srlg})

    srlgs_dict.update( { srlg : sub_dict } )

        
with open('/home/bfox/bafworld/mcp/tests/data/srlg_data.json', 'w') as outfile:
    json.dump(srlgs_dict, outfile, indent=2)

# Now we're going to print all the SRLGs with their data for each FRE

#        for key, value in fres_dict:

tpe_id_list = []
tpe_name_list = []

for tpe in tpes_list:
    pp.pprint(tpe)
    id = tpe['id']
    sub_dict = tpe['values']
    name = sub_dict['name'] + "::" + sub_dict['interface']  # node name and interface name
    print("sub_dict before:")
    pp.pprint(sub_dict)
    more_srlg_list = []
    for srlg in sub_dict['srlgs']:
        srlg_info = srlgs_dict[srlg]
        print(srlg_info)
        more_srlg_info = {"id" : srlg}
        more_srlg_info.update({"riskType": srlg_info['riskType']})
        more_srlg_info.update({"name": srlg_info['name']})
        more_srlg_list.append(more_srlg_info)
    sub_dict.update({"srlg_info" : more_srlg_list})
    print("sub_dict")
    pp.pprint(sub_dict)


    id_sub_dict = dict(sub_dict)
    tpe_id_list.append( { id : id_sub_dict})

    sub_dict.pop('name')
    sub_dict.update({"id": id})
    tpe_name_list.append({name: sub_dict})

with open('/home/bfox/bafworld/mcp/tests/data/tpe_info_by_id.json', 'w') as outfile:
    json.dump(tpe_id_list, outfile, indent=2)


with open('/home/bfox/bafworld/mcp/tests/data/tpe_info_by_name.json', 'w') as noutfile:
    json.dump(tpe_name_list, noutfile, indent=2)




