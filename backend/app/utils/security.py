from passlib.context import CryptContext

from jose import jwt, JWTError

from fastapi import Header, HTTPException

SECRET_KEY = "stackly_secret_key"

ALGORITHM = "HS256"

pwd_context = CryptContext(

    schemes=["bcrypt"],

    deprecated="auto"
)



def hash_password(password: str):

    return pwd_context.hash(password)



def verify_password(

    plain_password,

    hashed_password
):

    return pwd_context.verify(

        plain_password,

        hashed_password
    )



def create_access_token(data: dict):

    return jwt.encode(

        data,

        SECRET_KEY,

        algorithm=ALGORITHM
    )



def get_current_user(

    authorization: str = Header(None)
):

    if authorization is None:

        raise HTTPException(

            status_code=401,

            detail="Authorization header missing"
        )

    try:

       

        token = authorization.replace(

            "Bearer ",

            ""
        )

      
        payload = jwt.decode(

            token,

            SECRET_KEY,

            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")

        if email is None:

            raise HTTPException(

                status_code=401,

                detail="Invalid token"
            )

        return {

            "email": email
        }

    except JWTError:

        raise HTTPException(

            status_code=401,

            detail="Invalid token"
        )