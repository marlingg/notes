import psycopg2
from psycopg2.extras import DictCursor
from fastapi import FastAPI, Request, Form, Cookie
from pydantic import BaseModel, Field
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
from datetime import datetime
from starlette.middleware.sessions import SessionMiddleware
import user
from fastapi.responses import RedirectResponse
import db

app = FastAPI()
conn = psycopg2.connect(
    user = db.user,
    password = db.password,
    host = db.host,
    dbname = db.dbname
)


app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key"
)

templates = Jinja2Templates(directory="templates")

cursor = conn.cursor(cursor_factory=DictCursor)

class Post(BaseModel):
    title: str
    text: str
    author: str
    date: datetime = Field(default_factory=datetime.now)


if conn:
    print("+")

@app.post("/add")
def new_post(request: Request, title: str = Form(...),     text: str = Form(...), author: str = Form(...), user_id: str | None = Cookie(default=None)):
    sql = f"""
    INSERT INTO posts (author, textP, title, user_id)
    VALUES ('{author}', '{text}', '{title}', '{user_id}')
    """ 
    cursor.execute(sql)
    conn.commit()

    sql1 = f"SELECT * FROM posts WHERE user_id = {user_id}"
    cursor.execute(sql1)
    posts = cursor.fetchall()
    
    user_sql = f"SELECT user_name FROM users WHERE user_id = {user_id}"
    cursor.execute(user_sql)
    user_name = cursor.fetchall()

    return templates.TemplateResponse(
            name = "all_posts.html",
            request = request,
            context = {"all": posts, "user_name": user_name}
        )

@app.get("/add_new_html")
def add_new_html(request: Request):
    return templates.TemplateResponse(name = "add_posts.html", request = request)

@app.get("/all_html")
def html(request: Request, user_id: str | None = Cookie(default=None)):

    sql = f"SELECT * FROM posts WHERE user_id = {user_id}"
    cursor.execute(sql)
    posts = cursor.fetchall()

    user_sql = f"SELECT * FROM users WHERE user_id = {user_id}"
    cursor.execute(user_sql)
    user_name = cursor.fetchall()
    print(user_name)
    return templates.TemplateResponse(
        name = "all_posts.html",
        request = request, 
        context = { "all": posts, "user_name": user_name[0][1],"user_avatar": user_name[0][4], "user_id": user_id}
    )

@app.get("/delete")
def delete_post(post: int, request: Request, user_id: str | None = Cookie(default=None)):
    sql = f"DELETE FROM posts WHERE id={post}"
    cursor.execute(sql)
    conn.commit()


    sql1 = "SELECT * FROM posts"
    cursor.execute(sql1)
    posts = cursor.fetchall()

    

    # return templates.TemplateResponse(
    #         name = "all_posts.html",
    #         request = request, 
    #         context = { "all": posts, "user_id": user_id}
    #     )
    return RedirectResponse(
        url=f"/all_html?userid={user_id}",
        status_code=303
    )

@app.get("/post")
def post(id: int,  request: Request, user_id: str | None = Cookie(default=None)):
    sql = f"SELECT * FROM posts WHERE id={id}"
    cursor.execute(sql)
    post = cursor.fetchone() 
    return templates.TemplateResponse(
                name = "post.html",
                request = request, 
                context = { "post": post, "user_id": user_id}
            )


