# this branch will add the ability to read and write processed data to/from files
import csv

#   # STEP 1
def parse_course_record(course_string):
    ''' Cleans up course data, splits it into four tokens, and converts the 'credit' token to integer.

    Parameters:
      course_string (str)

    Returns:
      course (dict): maps labels (str) to tokens (str, int)
    '''

    # break string into a list 'tokens' with the .split method (delimiter: ',')
    tokens = course_string.split(',')
    # using a for loop, clean up each item in tokens with .strip and .upper (make sure to reassign!)
        # make sure to also capitalize the Zs in the course codes in gen_ed_categories
    for i in range(len(tokens)):
        tokens[i] = tokens[i].strip().upper()
    # convert credits (tokens[2]) into an integer
    tokens[2] = int(tokens[2])
    # create dictionary 'course' with keys 'code', 'name', 'credit', and 'status'
        # assign the contents of tokens as values, in index order (so 'code':[0], 'name':[1], etc)
    course = {'code':tokens[0], 'name':tokens[1], 'credit':tokens[2], 'status':tokens[3]}
    # return course
    return course


#   # STEP 2
def get_gen_ed_category(course_code, gen_ed_mapping):
    ''' Finds what Gen Ed category a course belongs to.

    Parameters:
      course_code (str),
      gen_ed_mapping (dict):
        - Keys: category names (str)
        - Values: list of strings

    Returns:
      category (str)
    '''

    # initialize category
    category = ""
    # write a for loop to iterate through the gen_ed_mapping keys
    for key in gen_ed_mapping:
        # if the course_code is in the values of a key, assign 'category' with that key
        if course_code in gen_ed_mapping[key]:
            category = key
    # if category is still unassigned, assign "uncategorized"
    if category == "":
        category = 'Uncategorized'
    
    return category


#   # STEP 3
def audit_credits(student_bins): # replaced hard-coded categories with the categories found in student_bins
    ''' Calculates total credits per Gen Ed category.

    Parameters:
      student_bins (dict):
        - Keys: category name (str),
        - Values: list of tuples (course_code: str, credits: int)

    Returns:
      totals (dict): maps category names (str) to total credits (int)
    '''
    # this docstring is a direct copy of the example in the 11/17 slides. i liked it a lot so im using it as a framework

    # initialize dict 'totals' with all category keys plus 'Uncategorized', all with value 0 for now
    totals = {}
    for key in student_bins:
        totals[key] = 0

    # nested for loops: outer loop goes through 'key in student_bin'
    for key in student_bins:
        # inner loop goes through 'cource in student_bin[key]' (to access the tuples)
        for course in student_bins[key]:
            # increment totals[key] by course[1] (totals and student_bin have matching key sets)
            totals[key] += course[1]
    return totals


#   # STEP 4
def bin_student_courses(transcript, gen_ed_mapping): # replaced hard-coded categories with categories found in gen_ed_mapping
    ''' Parses a student transcript and sorts completed courses into their Gen Ed categories.
    
    Parameters:
      transcript (tuple of strings),
      gen_ed_mapping (dict):
        - Keys: category names (str)
        - Values: list of strings
    
    Returns:
      bins (dict): with Gen Ed categories as keys, and lists of (code, credit) tuples for values
        - Keys: category names (str)
        - Values: lists of tuples (code: str, credit: int)
    '''

    # initialize dictionary 'bins' with empty lists for all categories + "UNCATEGORIZED"
    bins = {}
    for key in gen_ed_mapping:
        bins[key] = []
    bins['Uncategorized'] = []

    # loop over transcript - for course in transcript:
    for course in transcript:
        # call parse_course_records(course), assign to 'record'
        record = parse_course_record(course)
        # call get_gen_ed_category(record[code], gen_ed_mapping), assign to 'category'
        category = get_gen_ed_category(record['code'], gen_ed_mapping)

        # revision: make (code, credit) tuple 'course', then append to bins ONLY if status is complete
        #   AND the tuple does not already exist in the bin
        course = (record['code'], record['credit'])
        if record['status'] == 'COMPLETED' and course not in bins[category]:
            bins[category].append(course)
    return bins


#   # LAB 7 FUNCTIONS
def read_gen_ed_mapping(filename):
    '''Reads a tsv file and compiles a dictionary of gen ed categories and the courses they contain.

    Parameters:
      filename (str)

    Returns:
      gen_ed_dict (dict):
        Keys: category name (str)
        Values: list of tuples (course_code: str, credits: int)
    '''

    with open(filename, 'r') as file:
        gen_ed_dict = {}
        line_num = 0
        for line in file.readlines():
            # skip the first line
            if line_num == 0:
                line_num +=1
                continue

            # split line into a list by tab, assign to 'elements'
            elements = line.split('\t')
            course_code = []

            # split elements[0] if needed, create 'prefix'
            if '/' in elements[0]:
                prefix = elements[0].split('/')
            else:
                prefix = [elements[0]]

            # split elements[1] if needed, create 'number'
            if '/' in elements[1]:
                number = elements[1].split('/')
            else:
                number = [elements[1]]

            # nested for loop to clean up prefixes and numbers, then join into proper codes
            for i in prefix:
                if '(' in i: # no existing examples but im covering my bases
                    ind = i.find('(')
                    i = i[:ind-1]
                i = i.strip().upper()

                for j in number:
                    if '(' in j: # actual example that the above one is mirroring
                        ind = j.find('(')
                        j = j[:ind-1]
                    j = j.strip().upper()
                    code = (i + ' ' + j)
                    course_code.append(code)

            # populate dictionary with needed keys
            key = elements[3]
            if key not in gen_ed_dict:
                gen_ed_dict[key] = []
            gen_ed_dict[key] += course_code

    return gen_ed_dict


def read_student_transcript(filename):
    '''Reads a tsv file and converts it into a usable transcript.

    Parameters:
      filename (str)

    Returns:
      transcript (tuple of strings)
    '''

    # open filename and assign to 'file'
    with open(filename, 'r') as file:
        # create empty list and assign to 'transcript'
        transcript = []
        #use readlines and iterate over the file:
        line_num = 0
        for line in file.readlines():
            # skip the first three lines (increment counter and continue)
            if line_num < 3: # 0, 1, 2
                line_num +=1
                continue

            # split along the tabs, assign to elements
            elements = line.split('\t')
            # if el[2] (column C) is blank, skip it (continue)
            if elements[2] == '':
                continue

            # in el[2], find '-' and .replace it with a comma; assign to 'code_name'
            code_name = elements[2].replace('-', ',')
            # assign 'course' with [code_name, el[4], el[6]] # columns E and G
            course = [code_name, elements[4], elements[6]]
            # join 'course' into course_string using ','
            course_string = ','.join(course) # why is it shaped like this???

            # append course_string to 'transcript'
            transcript.append(course_string)

        # convert 'transcript' into tuple with tuple() function
        transcript = tuple(transcript)

    return transcript


def write_gen_ed_bins(student_id, course_bins):
    '''Records the sorted transcript and credit totals in a file named by ID.

    Parameters:
      student_id (str)
      course_bins (dict):
        - Keys: category name (str),
        - Values: list of tuples (course_code: str, credits: int)

    returns None
    '''

    # set filename to student_id.txt
    filename = student_id + '.txt'
    # open filename in write mode, assign to 'file'
    with open(filename, 'w') as file:
        # assign 'b_line' with ('-' * 44), we'll use it a lot
        b_line = ('-' * 44)
        fill = '-' # because apparently it wont take {string:->44} but it will take a variable. (lots of potential for this later)

        for key in course_bins:
            # write an f-string containing the key, field width 44, right aligned, fill character '-', followed by a newline
            category = f" {key}"
            file.write(f"{category:{fill}>44}\n")
            for course in course_bins[key]: # course will be formatted as a (code, credits) tuple
                file.write(f"[{course[0]}, {course[1]} credits] \n")
            # write b_line, followed by 2 newlines
            file.write(b_line)
            file.write('\n\n')

        # assign total_credits with audit_credits(course_bins)
        total_credits = audit_credits(course_bins)
        # write an f-string containing 'Total Credits:', field width 44, right aligned, fill character '-', followed by a newline
        file.write(f"{' Total Credits:':{fill}>44}\n")
        for key in total_credits:
            ind = key.find('(')
            category = key[:ind-1]
            file.write (f"{category:>32}: {total_credits[key]}\n")
        # write b_line, followed by newline
        file.write(b_line)
        file.write('\n')

    pass


# MAIN FUNCTION
def old_main(): # lab 6 testing and original main program statement!
    # sample dictionary from the lab document, for initial testing of get_gen_ed_category and bin_student_courses
    sample_categories = {
    "Creativity & Innovation (CI)": ["ART-133", "ART-291", "ENG-105", "GSWS-210", "MUS-330"],
    "Communication & Expression (CE)": ["ARTH-204", "ARTH-205", "BA-450", "BI-130", "MUS-311"],
    "Equity, Diversity, and Inclusion (EDI)": ["ART-450", "ENG-214", "ES-220", "GSWS-312","MUS-205"],
    "Inquiry & Analysis (IA)": ["GSWS-300", "ES-200", "ENG-280", "BI-101", "COMM-482"],
    "Numerical Literacy (NL)": ["CS-200", "MTH-111", "CS-346", "STAT-243Z"],
    "Purposeful Learning (PL)": ["WR-121Z","WR-122Z", "WR-123"],
    "Uncategorized": []
    }
    

    #   # Step 1 Testing
    # using the sample transcript from the doc
    # call parse_course_record() and print the result using each of the strings below as the argument:
    # print(parse_course_record("    MTH-111, Pre-calculus, 4, COMPLETED    "))
    # print(parse_course_record("  WR-121z, Composition I, 3, Completed   "))
    # print(parse_course_record("  WR-122z,  Composition II, 3, Incomplete   "))
    # print(parse_course_record("     GSWS-210, Violence Prevention, 4, completed"))
    # decided to write out expected outcomes in the doc instead of the code


    #   # Step 2 Testing
    # mapping dictionary from the doc is initialized at the top of main
    # hard-code some test values from the sample transcript, plus one that isn't in the dictionary
    # test_values = ['MTH-111', 'WR-121Z', 'WR-122Z', 'GSWS-210', 'MUS-101']
    # for code in test_values: # much faster way to test each variable
    #     print(get_gen_ed_category(code, sample_categories))
    # expected results, in order: Numerical Literacy, Purposeful Learning, PL again, Creativity+Innovation, Uncategorized


    #   # Step 3 Testing
    # student_bins = { # hard-coded sample, pared down from the sample category dict
    # "Creativity & Innovation (CI)": [("ART-133", 2), ("MUS-330", 4)],
    # "Communication & Expression (CE)": [("ARTH-204", 3)],
    # "Equity, Diversity, and Inclusion (EDI)": [("GSWS-312", 4)],
    # "Inquiry & Analysis (IA)": [("ENG-280", 2), ("COMM-482", 4)],
    # "Numerical Literacy (NL)": [("CS-200", 4), ("CS-346", 4)],
    # "Purposeful Learning (PL)": [("WR-121Z", 4)],
    # "Uncategorized (N/A)": [("CS-210", 2)]
    # }
    # print(audit_credits(student_bins))
    # expected results: CI:6, CE:3, EDI:4, IA:6, NL:8, PL:4, UC:2


    #   # Step 4 Testing
    # define a sample transcript, 2 courses
    # sample_transcript = (("    MTH-111, Pre-calculus, 4, COMPLETED    ", "  WR-121z, Composition I, 3, Completed   "))
    # # call bin_student_courses(sample_transcript, sample_categories) and print the result
    # test_result = bin_student_courses(sample_transcript, sample_categories)
    # for line in test_result:
    #     print(f"{line} -- {test_result[line]}") # should put every key-value pair on its own line i think?)
    # expected results: {CI: (ART-291, 4), EDI:("ES-200", 2), other cats empty}

    # then add more courses and call again:
    # sample_transcript = ("    MTH-111, Pre-calculus, 4, COMPLETED    ",
    #                      "  WR-123, Composition III, 4, Completed   ",
    #                      " Art-291 ,   Introduction to Sculpture, 4, completed",
    #                      "BI-468, Ethnobotany, 4, COMPLETED",
    #                      "  eng-106z, Introduction to poetry  , 4, incomplete",
    #                      "Mus-101, Intro to Music?, 2, completed"
    #                      )
    # test_result = bin_student_courses(sample_transcript, sample_categories)
    # for line in test_result:
    #     print(f"{line} -- {test_result[line]}")


    #   # STEP 5: Final Pipeline Integration & Testing
    # define a larger dictionary of courses for 'gen_ed_categories'. (ill add another 4, 5 classes per category? should do for now)
    extended_categories = {
    "Creativity & Innovation (CI)": ["ART-133", "ART-291", "ENG-105", "GSWS-210", "MUS-330",
                                  "COMM-222", "CS-210", "ES-327", "SPAN-319", "TA-220"],
    "Communication & Expression (CE)": ["ARTH-204", "ARTH-205", "BA-450", "BI-130", "MUS-311",
                                     "COMM-214", "COMM-330", "CS-310", "DCIN-200", "EMDA-202"],
    "Equity, Diversity, and Inclusion (EDI)": ["ART-450", "ENG-214", "ES-220", "GSWS-312","MUS-205",
                                         "BI-468", "CCJ-231", "COMM-200", "GSWS-222", "MUS-206"],
    "Inquiry & Analysis (IA)": ["GSWS-300", "ES-200", "ENG-280", "BI-101", "COMM-482",
                             "ARTH-346", "BA-483", "DCIN-201", "DCIN-362", "EMDA-250"],
    "Numerical Literacy (NL)": ["CS-200", "MTH-111", "CS-346", "STAT-243Z", "BA-218", "CS-346", "ES-101", "MTH-212"],
    "Purposeful Learning (PL)": ["WR-121Z","WR-122Z", "WR-123",], # oh thats literally all the PL classes
    "Uncategorized": [] 
    }
    # define a 'transcript' tuple with messy course strings
    # im leaving them all named after their categories instead of giving them real course names.
        # the name doesnt make it out of bin_courses anyway, and this makes totalling expected outcomes faster
    
    transcript = (" ART-133, creativity+innovation 1, 4, completed", "eng-105,  creativity+innovation II, 4, incomplete",
                  "   BI-130, comm+expression I, 4, Completed    ",  "  ES-220, equ+div+incl I,  4, completed  ",
                  "CS-200, numerical literacy I  , 4, cOMPLETED ",   "   DCIN-201, inquiry+analysis I, 4, COMPLETED",
                  "WR-121z, Purposeful Learning I, 4, Completed",    "WR-122Z, purposeful learning II, 4, comPLETed",
                  "Mus-101, Uncategorized I, 3, completed", "Mus-101, Uncategorized I, 3, completed")
    # okay thats one per category plus one that isnt, 2 in PL, and an incomplete in CI
    
    # call bin_student_courses(trancript, extended_categories) and store the result in final_bins
    final_bins = bin_student_courses(transcript, extended_categories)
    # print(final_bins) to check that it worked right
    for key in final_bins:
        print(f"{key:33}: {final_bins[key]}")

    print() # spacer

    # call audit_credits(final_bins) and store the result in a variable
    final_credits = audit_credits(final_bins)
    # print that variable to check on it
    for key in final_credits:
        print(f"{key:33}: {final_credits[key]}")
# NEW MAIN FUNCTION
def main():
    if __name__ == '__main__': # don't run if imported, only if run directly

        # LAB 7 TEST 1: read gen ed file
        # test = read_gen_ed_mapping('gen_ed_abridged.tsv')
        # for key in test:
        #     print(key)
        #     print(test[key])
        #     print()

        # LAB 7 TEST 2: read student transcript file
        # test = read_student_transcript('student_abridged.tsv')
        # for item in test:
        #     print(item)
        #     print( parse_course_record(item) )
        #     print()

        # LAB 7 TEST 3: write results to new file
        # test_bins = {
        # "Communication & Expression (CE)": [("ARTH 205", 4), ("COMM 330", 4), ("SPAN 201", 4)],
        # "Equity, Diversity, and Inclusion (EDI)": [("BI 468", 4), ("MUS 205", 4)],
        # "Inquiry & Analysis (IA)": [("ARTH 450", 4), ("ES 102L", 2)]
        # }
        # write_gen_ed_bins("940-555", test_bins) # this time i really dont have to assign it to a variable lol

        # ACTUAL PROGRAM
        readme = '''
        Welcome to the SOU Gen Ed Capacities Bin-Sorter. Please read the instructions completely.
        This program takes .tsv (tab-separated value) files, in order to handle commas in course names.
        Spreadsheets can and should be downloaded in this format.

        Please ensure that the folder where the program is located contains an up-to-date copy of the Gen Ed
        capacities spreadsheet, entitled "SOU_GenEd_Capacities.tsv". A course can have multiple prefixes and
        course numbers, as long as they are separated by a '/' character. Course information provided inside
        parentheses will be ignored.

        The student transcript file being processed should also be within the program folder. File names are
        case-sensitive and should contain the file extension (.tsv). Duplicate course-codes will not be
        counted more than once. Unique courses that are not found in the Gen Ed file will be listed in
        'Uncategorized'. Course codes missing a letter (e.g. 112 instead of 112z) are also 'Uncategorized'.

        Processed data file will be named exactly after the provided student id. If a file of the same name
        already exists, it will be overwritten.


        '''

        print(readme)
        student_id = input("Enter the student ID:  ")
        student_transcript = input("Enter the file name:  ")

        gen_ed_map_data = read_gen_ed_mapping("SOU_GenEd_Capacities.tsv")
        transcript_data = read_student_transcript(student_transcript)
        final_bins = bin_student_courses(transcript_data, gen_ed_map_data)
        write_gen_ed_bins(student_id, final_bins)

        pass


print()
main()
print()