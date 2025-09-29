from bs4 import BeautifulSoup # type: ignore
from elements import *
import json
from helper import parse_html_string_to_dict
import os

# Name: Muhammad Ahmed 
# This class parses the HTML file and extracts headings, images, and links
class AccessHTML:
    def __init__(self, html_file):
        # Open the HTML file and read its content
        with open(html_file, "r") as f:
            html_string = f.read()
        
        # Parse the HTML file using BeautifulSoup
        soup = BeautifulSoup(html_string, 'html.parser')
        html_dict = parse_html_string_to_dict(soup)
        
        # Save the parsed content to a JSON file for debugging
        with open(html_file[:-5]+".json", "w") as json_file:
            json_file.write(json.dumps(html_dict, indent=2))

        # Initialize list to store elements and counter for page order
        self.elements = []
        self.num_elements = 0
        self.parse_site(html_dict)

    # Function to parse HTML elements recursively
    def parse_site(self, html_element_dict):
        tag = html_element_dict['tag']
        
        # If the tag is a heading, create a Heading object
        if tag in Heading.TAGS:
            txt = html_element_dict['attributes'].get('text')
            self.elements.append(Heading(self.num_elements, int(tag[-1]), txt))
            self.num_elements += 1

        # If the tag is an image, create an Image object
        elif tag in Image.TAGS:
            src = html_element_dict['attributes'].get('src')
            alt = html_element_dict['attributes'].get('alt')
            self.elements.append(Image(self.num_elements, src, alt))
            self.num_elements += 1

        # If the tag is a link, create a Link object
        elif tag in Link.TAGS:
            src = html_element_dict['attributes'].get(Link.SRC_ATTR)
            text = html_element_dict['attributes'].get('text')
            self.elements.append(Link(self.num_elements, src, text))
            self.num_elements += 1

        # Recursively parse children elements
        if 'children' in html_element_dict:
            for child in html_element_dict['children']:
                self.parse_site(child)

    # Function to format and print the elements as a table
    def __str__(self):
        header = f"| {'Page Order':<10} | {'Element Type':<15} | {'Text or Alt':<30} |\n"
        s = header + "-"*len(header) + '\n'
        for element in self.elements:
            s += element.get_table_str() + '\n'
        return s

    # Function to get elements of a specific type (heading, image, link)
    def get_elements(self, elem_type):
        self.sort_by("TYPE")  # Sort elements by type first
        start_idx = self._find_idx(elem_type, "FIRST")        
        stop_idx_inc = self._find_idx(elem_type, "LAST")
        return self.elements[start_idx:stop_idx_inc+1]

    # Binary search to find the index of the first or last occurrence of a type
    def _find_idx(self, elem_type, loc="FIRST"):
        left, right = 0, len(self.elements) - 1
        result = -1
        while left <= right:
            mid = (left + right) // 2
            if self.elements[mid].ELEM_TYPE == elem_type:
                result = mid
                if loc == "FIRST":
                    right = mid - 1  # Search left
                else:
                    left = mid + 1  # Search right
            elif self.elements[mid].ELEM_TYPE < elem_type:
                left = mid + 1
            else:
                right = mid - 1
        return result

    # Function to sort elements by type or page order
    def sort_by(self, sort_by="TYPE"):
        if sort_by == "TYPE":
            # Sort elements by type (Insertion Sort)
            for i in range(1, len(self.elements)):
                key = self.elements[i]
                j = i - 1
                while j >= 0 and (self.elements[j].ELEM_TYPE > key.ELEM_TYPE or
                                  (self.elements[j].ELEM_TYPE == key.ELEM_TYPE and self.elements[j].order > key.order)):
                    self.elements[j + 1] = self.elements[j]
                    j -= 1
                self.elements[j + 1] = key

        elif sort_by == "PAGE_ORDER":
            # Sort elements by page order (Merge Sort)
            self.elements = self.merge_sort(self.elements)

    # Merge sort helper function
    def merge_sort(self, arr):
        if len(arr) <= 1:
            return arr

        mid = len(arr) // 2
        left = self.merge_sort(arr[:mid])
        right = self.merge_sort(arr[mid:])

        return self.merge(left, right)

    # Merge function for Merge Sort
    def merge(self, left, right):
        sorted_arr = []
        i = j = 0

        while i < len(left) and j < len(right):
            if left[i].order <= right[j].order:
                sorted_arr.append(left[i])
                i += 1
            else:
                sorted_arr.append(right[j])
                j += 1

        sorted_arr.extend(left[i:])
        sorted_arr.extend(right[j:])

        return sorted_arr

# TESTING CODE
if __name__ == "__main__":
    # Test with headings only
    print("Test: Headings Only")
    site_file = "headings_only.html"
    p = AccessHTML(site_file)
    print(p)

    # Test with links only
    print("Test: Links Only")
    site_file = "links_only.html"
    p = AccessHTML(site_file)
    print(p)

    # Test with images only
    print("Test: Images Only")
    site_file = "images_only.html"
    p = AccessHTML(site_file)
    print(p)

    # Test sorting by TYPE
    print("Test: Sort by TYPE")
    site_file = "partialwebsite.html"
    p = AccessHTML(site_file)
    p.sort_by("TYPE")
    print(p)

    # Test sorting by PAGE_ORDER
    print("Test: Sort by PAGE_ORDER")
    p.sort_by("PAGE_ORDER")
    print(p)
