#!/usr/bin/env python


"""
Author: Barbara A. Fox <bfox@ciena.com>

This program takes the XML saved on the device with:

config backup filename <file>

The file can then be uploaded to a server.  Sample upload command:

config upload url scp://<server>/<filename> username <user> password <password>

to convert the file use the command:

python3 convert_xml.py <file.xml> <file.cli> <release>


This program opens the xml file and converts it into a tree. It then needs to
manipulate the tree and does this based on information in external files.

    data/keys.json    - for each keyword, what are the keys for any instances in
                        that tree.  The keyword describing the key is dropped and
                        the key is added to the previous keyword.
    data/order.json   - the XML is in alphabetical order.  The 10.x system requires
                        commands in a particular order.  In this file, we describe
                        the order of both the root and the sub-trees.  Anything not
                        specified in the order is left to the end.
    data/combine.json - for CLI commands that require components in the same
                        command, combine should be added to this file.

"""


import json
import logging
import sys
import xml.etree.ElementTree as ET
from anytree import NodeMixin, RenderTree


class XmlNode(NodeMixin):
    def __init__(self, name, txt, typ, level, cli, parent=None, children=None):
        self.name = name
        self.txt = txt
        self.typ = typ
        self.level = level
        self.cli = cli
        self.parent = parent
        if children:
            self.children = children



class ConvertXml():

    def __init__(self):
        self.hdlr = logging.FileHandler('xml-comparison.log')
        self.formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')

    @staticmethod
    def convert_string_to_tree(xml_string):

        return ET.fromstring(xml_string)

## Create tree from XML

    def create_tree(self, xml_branch, parent, level):

        txt = ""
        typ = 'key'
        cli = ''
        tags = xml_branch.tag.split("}")
        name = tags[1]
        if name == 'interfaces' and parent.name == 'root':
            name = "oc-if:" + name

        # There's a bug here if the value is multiple lines - like the
        # motd-banner
        if xml_branch.text:
            if xml_branch.text.find("\n") == -1:
                txt = xml_branch.text
                if ' ' in txt:
                    txt = '"' + txt + '"'
                typ = 'element'
                cli = name + " " + txt

        child = XmlNode(name, txt, typ, level, cli, parent, None)
        child_branches = xml_branch.getchildren()
        for this_child in child_branches:
            self.create_tree(this_child, child, level+1)


## Reorder sub-trees to order required by device

    def reorder_tree(self, parent, order):

        ordered_children = []
        word = parent.name.split()[0]
        if word in order:
        # if parent.name in order:
        #     tree_order = [v for k,v in order.items() if k in parent.name]
            real_order = tree_order[word]
            if real_order:
                for place in real_order:
                    for kid in parent.children:
                        if kid.name == place:
                            ordered_children.append(kid)
            # move the rest that weren't specified in order list
                for kid in parent.children:
                    # if kid.name not in tree_order[0]:
                    if kid.name not in real_order:
                        ordered_children.append(kid)
                parent.children = ordered_children

        for child in parent.children:
            self.reorder_tree(child, order)


## Remove leaf names of keys

    def remove_keys(self, parent, keys):

        if parent.typ == 'key':
            vals = [v for k, v in keys.items() if k == parent.name]
            if vals:
                for kid in parent.children:
                    if kid.name in vals[0]:
                        if kid.txt == '':
                            kid.txt = '""'

                        parent.name = parent.name + " " + kid.txt
                        parent.typ = 'index'
                        kid.parent = None            # remove the child

            if parent.is_leaf:
                parent.typ = 'element'
                parent.cli = parent.name + ' '

        elif parent.typ == 'element':
            parent.cli = parent.name + " " + parent.txt
        for child in parent.children:
            self.remove_keys(child, keys)


## Create CLI for XML, combine any keywords that need to be in same command
## (based on NEs requirements)

    def create_cli(self, parent, cli, combines):

        i = 0
        num_kids = len(parent.children)
        # if it's an index, it will already have the index value attached to the parent
        # name - need to get the keyword
        if parent.typ == 'index' or parent.typ == 'key':
            combo_key = parent.name.split(' ', 1)[0]
        else:
            combo_key = parent.name

        if combines and combo_key in combines:
            combine_keys = combines[combo_key]
        else:
            combine_keys = None

        for child in parent.children:
            i += 1
            self.create_cli(child, parent.cli, combines)
            # if child.is_leaf:

            if parent.typ == 'key':
                if i == num_kids:   # on last child
                    all_elements = True
                    for kid in parent.children:
                        if kid.typ != 'element':
                            all_elements = False
                    if all_elements:
                        if len(child.siblings) == 0 and parent.typ == 'key':
                            parent.typ = 'element'

                        parent.cli = parent.name
                        if not combine_keys:
                            combine_keys = parent.children
                        for kid in combine_keys:
                            parent.cli = parent.cli + " " + kid.cli
                            kid.parent = None
                        # if (parent.typ == 'index'):
                        #     parent.name = parent.cli
            elif parent.typ == 'index' and combine_keys:
                if i == num_kids:   # on last child
                    # Some keys might be combined and some might remain
                    # separate.  Need to deal with all of them (case in point -
                    # egress-qos scheduler-profile)
                    parent.cli = parent.name
                    first = None
                    num_combined = 0
                    for kid in parent.children:
                        if kid.name.split()[0] in combine_keys:
                            if first is None:
                                first = kid
                                num_combined += 1
                            else:
                                first.cli = first.cli + " " + kid.cli
                                kid.parent = None
                                num_combined += 1

                    if num_combined == num_kids:
                        parent.cli = parent.cli + " " + first.cli
                        first.parent = None
                    parent.name = parent.cli


## Write CLI to file

    def write_cli(self, parent, cli, c):

        if parent.typ == 'key':
            if parent.cli != '':
                parent.cli = cli + ' ' + parent.cli + ' '
            else:
                parent.cli = cli + parent.name + ' '
        elif parent.typ == 'index':
            parent.cli = cli + parent.name + ' '
        elif parent.typ == 'element':
            parent.cli = cli + ' ' + parent.cli

        if parent.is_leaf:
            c.write(parent.cli + '\n')

        for child in parent.children:
            self.write_cli(child, parent.cli, c)



# Mainline of Program
#
# Configuration can be downloaded from 10.x device with the command
#
#  config upload url scp://<ipaddr>/<file> username <user> password <pass>
#
#


if len(sys.argv) < 3:
    print("Usage:  test_parsing.py <xml file> <cli file> [<release>]")
    sys.exit()

rel = 'data/10.4'
if len(sys.argv) == 4:
    rel = 'data/' + sys.argv[3] 

file_name = sys.argv[1]
print("XML filename is " + file_name)

with open(file_name) as current_cfg:
    current_xml = current_cfg.read()

with open(rel + '/keys.json') as json_file:
    keys = json.load(json_file)

with open(rel + '/order.json') as order_file:
    order = json.load(order_file)
 
with open(rel + '/combine.json') as combine_file:
    combine = json.load(combine_file)

c = open(sys.argv[2], 'w')
print("CLI filename is " + sys.argv[2])

#
# ET package is parsing the XML file first.

now = ET.fromstring(current_xml)

comparator = ConvertXml()

root_node = XmlNode("root", "", "root", 0, '', None, None)

# First, read the XML and create full trees based on XML with no regard to NETCONF/YANG Model
kids = now.getchildren()

for kid in kids:
    comparator.create_tree(kid, root_node, 0)


# Reorder highest level tree

root_order = [v for k, v in order.items() if k == 'root']
ordered_children = []
if root_order:
    for place in root_order[0]:
        for kid in root_node.children:
            if kid.name == place:
                ordered_children.append(kid)
    # move the rest that weren't specified in order list
    for kid in root_node.children:
        if kid.name not in root_order[0]:
            ordered_children.append(kid)

    root_node.children = ordered_children


# Reorder children in sub-trees

children = root_node.children

for child in children:
    if child.name in order:
        tree_order = order[child.name]
        comparator.reorder_tree(child, tree_order)


# Now the XML tree is complete
# For every keyword, we're going to move the NETCONF "keys" with their keyword.

children = root_node.children


for child in children:
    if child.name in keys:
        child_keys = keys[child.name]
        comparator.remove_keys(child, child_keys)

#    print("*********" + child.name + "***************")
#    print(RenderTree(child).by_attr("name"))

children = root_node.children

for child in children:
    if child.name.split()[0] in combine:
        combine_keys = combine[child.name.split()[0]]
    else:
        combine_keys = None
    comparator.create_cli(child, '', combine_keys)

comparator.write_cli(root_node, '', c)

#print("************CLI*******************")
#print("**************Tree****************")
#print(" ")
#print(RenderTree(root_node).by_attr("cli"))

c.close()
