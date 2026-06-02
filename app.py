from flask import Flask,render_template,request,redirect,send_file
import sqlite3
import pandas as pd

app=Flask(__name__)

CONTACTS_PER_PAGE=10


@app.route("/")
def home():

    search=request.args.get("search","")

    state=request.args.get("state","")

    party=request.args.get("party","")

    page=int(

        request.args.get(

            "page",

            1

        )

    )

    message=request.args.get(

        "message",

        ""

    )

    offset=(

        page-1

    )*CONTACTS_PER_PAGE

    connection=sqlite3.connect(

        "contacts.db"

    )

    cursor=connection.cursor()

    cursor.execute("""

SELECT *

FROM contacts

WHERE

(

name LIKE ?

OR city LIKE ?

OR designation LIKE ?

OR political_party LIKE ?

OR phone LIKE ?

)

AND state LIKE ?

AND political_party LIKE ?

LIMIT ?

OFFSET ?

""",

(

f"%{search}%",

f"%{search}%",

f"%{search}%",

f"%{search}%",

f"%{search}%",

f"%{state}%",

f"%{party}%",

CONTACTS_PER_PAGE,

offset

))

    contacts=cursor.fetchall()

    cursor.execute(

        "SELECT COUNT(*) FROM contacts"

    )

    total=cursor.fetchone()[0]

    total_pages=max(

        1,

        (

            total+

            CONTACTS_PER_PAGE-1

        )//

        CONTACTS_PER_PAGE

    )

    result_count=len(

        contacts

    )

    connection.close()

    return render_template(

        "index.html",

        contacts=contacts,

        total=total,

        page=page,

        total_pages=total_pages,

        result_count=result_count,

        message=message

    )



@app.route("/add",methods=["POST"])
def add_contact():

    connection=sqlite3.connect(

        "contacts.db"

    )

    cursor=connection.cursor()

    phone=request.form["phone"]

    email=request.form["email"]

    cursor.execute(

        "SELECT * FROM contacts WHERE phone=? OR email=?",

        (

            phone,

            email

        )

    )

    duplicate=cursor.fetchone()

    if duplicate:

        connection.close()

        return redirect(

            "/?message=Duplicate Contact"

        )

    cursor.execute("""

INSERT INTO contacts(

state,

city,

name,

gender,

designation,

ward_name,

ward_number,

special_position,

political_party,

mode,

phone,

email,

praja_member,

fellows,

meeting_day,

meeting_month,

meeting_year,

minutes

)

VALUES(

?,?,?,?,?,?,?,?,?,?,

?,?,?,?,?,?,?,?

)

""",

(

request.form["state"],
request.form["city"],
request.form["name"],
request.form["gender"],
request.form["designation"],
request.form["ward_name"],
request.form["ward_number"],
request.form["special_position"],
request.form["political_party"],
request.form["mode"],
request.form["phone"],
request.form["email"],
request.form["praja_member"],
request.form["fellows"],
request.form["meeting_day"],
request.form["meeting_month"],
request.form["meeting_year"],
request.form["minutes"]

))

    connection.commit()

    connection.close()

    return redirect(

        "/?message=Record Added"

    )



@app.route("/view/<int:id>")
def view_record(id):

    connection=sqlite3.connect(

        "contacts.db"

    )

    cursor=connection.cursor()

    cursor.execute(

        "SELECT * FROM contacts WHERE id=?",

        (id,)

    )

    contact=cursor.fetchone()

    connection.close()

    return render_template(

        "view.html",

        contact=contact

    )



@app.route("/delete/<int:id>")
def delete_contact(id):

    connection=sqlite3.connect(

        "contacts.db"

    )

    connection.execute(

        "DELETE FROM contacts WHERE id=?",

        (id,)

    )

    connection.commit()

    connection.close()

    return redirect(

        "/?message=Deleted"

    )



@app.route("/edit/<int:id>")
def edit_contact(id):

    connection=sqlite3.connect(

        "contacts.db"

    )

    cursor=connection.cursor()

    cursor.execute(

        "SELECT * FROM contacts WHERE id=?",

        (id,)

    )

    contact=cursor.fetchone()

    connection.close()

    return render_template(

        "edit.html",

        contact=contact

    )



@app.route("/import",methods=["POST"])
def import_excel():

    file=request.files["excel_file"]

    df=pd.read_excel(

        file

    )

    inserted=0

    skipped=0

    connection=sqlite3.connect(

        "contacts.db"

    )

    cursor=connection.cursor()

    for _,row in df.iterrows():

        cursor.execute(

            "SELECT * FROM contacts WHERE phone=? OR email=?",

            (

                str(

                    row["Contact Number"]

                ),

                row["Email"]

            )

        )

        duplicate=cursor.fetchone()

        if duplicate:

            skipped+=1

            continue

        inserted+=1

        cursor.execute("""

INSERT INTO contacts(

state,

city,

name,

gender,

designation,

ward_name,

ward_number,

special_position,

political_party,

mode,

phone,

email,

praja_member,

fellows,

meeting_day,

meeting_month,

meeting_year,

minutes

)

VALUES(

?,?,?,?,?,?,?,?,?,?,

?,?,?,?,?,?,?,?

)

""",

(

row["State"],
row["City"],
row["Name"],
row["Gender"],
row["Designation"],
row["Ward Name"],
row["Ward Number"],
row["Special Position"],
row["Political Party"],
row["Mode"],
str(row["Contact Number"]),
row["Email"],
row["Praja Member"],
row["Fellows"],
row["Day"],
row["Month"],
row["Year"],
row["Minutes"]

))

    connection.commit()

    connection.close()

    return redirect(

f"/?message=Imported:{inserted} Skipped:{skipped}"

    )



@app.route("/export")
def export_excel():

    connection=sqlite3.connect(

        "contacts.db"

    )

    df=pd.read_sql_query(

        "SELECT * FROM contacts",

        connection

    )

    connection.close()

    filename="praja_export.xlsx"

    df.to_excel(

        filename,

        index=False

    )

    return send_file(

        filename,

        as_attachment=True

    )



if __name__=="__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=True

    )