from flask import Flask, render_template, request
app = Flask(__name__, template_folder='templates')
#-------------------------The-Flask-Part---------------------------------------------
#-----------------------------AI-Code------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    message = ""

    if request.method == "POST":
        if "name" in request.form:
            message = add_contact(request.form["name"], contacts)
        elif "search_name" in request.form:
            message = search_by_lowercase(request.form["search_name"], contacts)

    return render_template("index.html", message=message)
#------------------------AI-Ends-----------------------------------------------------

contacts = [
    "Alice",
    "Bob",
    "Charlie",
    "David",
    "Emma",
    "Frank",
    "Grace",
    "Hannah",
    "Ivan",
    "Julia"
]

def add_contact(name, word_list):       #add names
    word_list.append(name)
    return f"Contact added: {name}"


def search_by_lowercase(word, word_list):       #search name
    word_lower = word.lower()
    i = 0
    while i < len(word_list):
        if word_list[i].lower() == word_lower:
            return f"Contact found: {word_list[i]}"
        i += 1
    return "The contact is not in the list"


if __name__ == "__main__":      #main fucntion
    app.run(debug=True)