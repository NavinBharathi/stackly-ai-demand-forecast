from fastapi import APIRouter

from pydantic import BaseModel

from app.utils.security import (

    hash_password,

    verify_password,

    create_access_token
)

import json

import os

router = APIRouter()

DB_PATH = "app/database/users.json"

# LOAD USERS

def load_users():

    if not os.path.exists(DB_PATH):

        with open(DB_PATH, "w") as f:

            json.dump([], f)

    with open(DB_PATH, "r") as f:

        return json.load(f)


def save_users(users):

    with open(DB_PATH, "w") as f:

        json.dump(users, f, indent=4)


class RegisterModel(BaseModel):

    username: str

    email: str

    password: str

class LoginModel(BaseModel):

    email: str

    password: str



@router.post("/register")

def register(user: RegisterModel):

    users = load_users()

    for existing_user in users:

        if existing_user["email"] == user.email:

            return {

                "message":
                "Email already exists"
            }

    hashed_password = hash_password(
        user.password
    )

    new_user = {

        "username":
        user.username,

        "email":
        user.email,

        "password":
        hashed_password
    }

    users.append(new_user)

    save_users(users)

    return {

        "message":
        "User registered successfully"
    }


@router.post("/login")

def login(user: LoginModel):

    users = load_users()

    for existing_user in users:

        if existing_user["email"] == user.email:

            valid_password = verify_password(

                user.password,

                existing_user["password"]
            )

            if valid_password:

                token = create_access_token({

                    "sub":
                    existing_user["email"]
                })

                return {

                    "access_token":
                    token,

                    "token_type":
                    "bearer"
                }

    return {

        "message":
        "Invalid email or password"
    }