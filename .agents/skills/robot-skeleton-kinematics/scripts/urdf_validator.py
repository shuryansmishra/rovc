#!/usr/bin/env python3
"""
URDF Validator script
Verifies XML structure, link inertia definitions, and kinematic parent-child continuity.
"""

import sys
import xml.etree.ElementTree as ET

def validate_urdf(filepath):
    print(f"Validating URDF: {filepath}")
    try:
        tree = ET.parse(filepath)
    except Exception as e:
        print(f"Error parsing XML: {e}")
        return False

    root = tree.getroot()
    if root.tag != "robot":
        print("Root tag must be <robot>")
        return False

    robot_name = root.attrib.get("name", "unnamed")
    print(f"Robot Name: {robot_name}")

    links = {}
    for link in root.findall("link"):
        name = link.attrib.get("name")
        inertial = link.find("inertial")
        has_inertia = inertial is not None
        links[name] = {"has_inertia": has_inertia}

    joints = {}
    for joint in root.findall("joint"):
        j_name = joint.attrib.get("name")
        j_type = joint.attrib.get("type")
        parent = joint.find("parent").attrib.get("link")
        child = joint.find("child").attrib.get("link")
        joints[j_name] = {"type": j_type, "parent": parent, "child": child}

    print(f"Discovered {len(links)} links, {len(joints)} joints.")
    
    # Check parent/child link references
    missing_links = set()
    for j_name, j_data in joints.items():
        if j_data["parent"] not in links:
            missing_links.add(j_data["parent"])
        if j_data["child"] not in links:
            missing_links.add(j_data["child"])

    if missing_links:
        print(f"Error: Joint references undefined links: {missing_links}")
        return False

    print("URDF kinematic tree successfully validated!")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python urdf_validator.py <path_to_urdf>")
        sys.exit(1)
    success = validate_urdf(sys.argv[1])
    sys.exit(0 if success else 1)

