import psycopg2
from psycopg2.extras import DictCursor
from fastapi import FastAPI, Request, Form, Response, Cookie
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
import notes
from fastapi.responses import RedirectResponse

app = notes.app


templates = notes.templates
conn = notes.conn
cursor = notes.conn.cursor(cursor_factory=DictCursor)

class User(BaseModel):
    user_name: str
    user_password: str



@app.get("/")
def start(request: Request):
    return templates.TemplateResponse(name = "start.html", request = request)


@app.get("/create_accont")
def create_accont(request: Request):
    return templates.TemplateResponse(name = "account_create.html", request = request)

@app.post("/new_account")
def new_account(request:Request, name: str = Form(...), password: str = Form(...)):
    
    sql = f"INSERT INTO users(user_name, user_password) VALUES(%s, %s)"
    cursor.execute(sql, (name, password))
    conn.commit()



    return templates.TemplateResponse(name = "after_account_create.html", request = request, context = {"user_name": name})

@app.get("/autorization")
def autorization123(request: Request):
    return templates.TemplateResponse(name = "autorization.html", request = request)  

@app.post("/account_check")
def account_check(request:Request, response: Response, name: str = Form(...), password: str = Form(...)):
    sql_name = f"SELECT user_id, user_password, user_name FROM users WHERE user_name = '{name}'"
    cursor.execute(sql_name)
    check_info = cursor.fetchone()
    print(check_info)


    if check_info is None:
        return {"status": 666}
    
    if name == check_info[2]:
        if password == check_info[1]:
            response = RedirectResponse(url="/all_html", status_code=303)
            response.set_cookie(
            key="user_id",
            value=str(check_info[0])
            )
            return response
        else:
            return {"status": 228}
    else:
        return {"status": 333}


@app.get("/profile")
def profile(request: Request ,user_id: str | None = Cookie(default = None)):                                               
    sql = f"SELECT user_name, registration_date, user_avatar FROM users WHERE user_id = {user_id}"
    cursor.execute(sql)
    user_name = cursor.fetchall()
    print(user_name[0][2])
    return templates.TemplateResponse(name = "profilee.html",
                                       request = request,
                                         context = {"user_name": user_name[0][0],
                                                    "reg_date": user_name[0][1],
                                                    "user_avatar": user_name[0][2],
                                                    "user_id": user_id})


@app.post("/update_avatar")
def user_avatar(request: Request, avatar_url: str = Form(...), user_id: str | None = Cookie(default = None)):
    sql = f"""UPDATE users
        SET user_avatar = %s
        WHERE user_id = %s;"""

    cursor.execute(sql, (avatar_url, user_id))
    conn.commit()
    return RedirectResponse(
            url=f"/profile?user_id={user_id}",
            status_code=303 
        )

@app.post("/update_name")
def user_avatar(request: Request, new_name: str = Form(...), user_id: str | None = Cookie(default = None)):
    sql = f"""UPDATE users
        SET user_name = %s
        WHERE user_id = %s;"""

    cursor.execute(sql, (new_name, user_id))
    conn.commit()
    return RedirectResponse(
            url=f"/profile?user_id={user_id}",
            status_code=303 
        )
