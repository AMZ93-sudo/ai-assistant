from google import genai
import csv
# Read the API key from environment
client= genai.Client()


# function to call Gemini 3.5flash free API
def get_llm_response(prompt):

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text

# function to print LLM response
def print_llm_response(prompt):

    response=client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents= prompt
    )
    print(response.text)


def open_cv_file(file_name):

    f= open(file_name,'r',newline="",encoding="utf-8")
    reader=csv.DictReader(f)
    row_data= list(reader)
    # for row in reader:
    #     row_data= row["row"]
    f.close()
    return row_data