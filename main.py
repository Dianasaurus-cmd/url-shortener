from fastapi import FastAPI, Path
from typing import Optional
from pydantic import BaseModel
from itertools import product
from string import printable
from fastapi.responses import RedirectResponse
import random
import sqlite3

#mutst commit data or no changes will be saves
#each entry will have - code, url
#sql command inside of triple quotes - MUST be written in SQL format
symbols = printable.replace(" ","").replace("/","")
app = FastAPI()

def generate_short_code():
    return random.choice([''.join(x) for x in product(symbols,repeat = 3)])

@app.get("/create_database")
def create_database():
    connection = sqlite3.connect("database.db")
    cursor = connection.cursor() #lets you send and receive commands back and forth
    sql_command = """CREATE TABLE sample (
    url_short VARCHAR,
    url_long VARCHAR )"""
    cursor.execute(sql_command)
    connection.close()
    return {'message':"database is made"}
 
#where works as if 
@app.post("/shorten")
def create_short_url(url: str):
    code = generate_short_code()
    connection = sqlite3.connect("database.db")
    cursor = connection.cursor() #lets you send and receive commands back and forth
    cursor.execute(f'''SELECT * FROM sample ''')
    results =  cursor.fetchall()
    results_short = [i[0] for i in results]
    results_long = [i[1] for i in results]
    if url in results_long:
        return {'message':'the url is already shortened'}
    while code in results_short:
        code = generate_short_code()
    cursor.execute("INSERT INTO sample VALUES (?, ?)", (code, url))
    connection.commit()
    connection.close()
    return {code : url}


@app.get("/urls")
def show():
    connection = sqlite3.connect("database.db")
    cursor = connection.cursor() #lets you send and receive commands back and forth
    cursor.execute("SELECT * FROM sample")
    results = cursor.fetchall()
    connection.close()
    show_results = {}
    for i in results:
        show_results[i[0]] = i[1]
    return show_results


@app.get("/{new_path}")
def redirect(new_path):
    print(new_path)
    connection = sqlite3.connect("database.db")
    cursor = connection.cursor() #lets you send and receive commands back and forth
    cursor.execute("SELECT url_long FROM sample WHERE url_short = ?", (new_path,))
    results = cursor.fetchall()[0][0]
    return RedirectResponse(results)



#how yo update in sql