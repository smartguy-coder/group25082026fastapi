from fastapi import APIRouter, Request, Form, status, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from routers.api import register_user, login_user, get_products, get_product
from routers.dependencies import get_current_user
from routers.utils import set_cookies, delete_cookies

router = APIRouter()

templates = Jinja2Templates(directory='templates')


@router.get("/")
async def index(request: Request, q: str = '', user_and_tokens: dict = Depends(get_current_user)):
    # print(request.__dict__)
    context = {
        "page_title": 'main page',
        'user': user_and_tokens,
        "products": await get_products(q)
    }

    response = templates.TemplateResponse(request=request, name='index.html', context=context)
    set_cookies(response, user_and_tokens)
    return response


@router.get("/{product_uuid}")
async def product_detail(request: Request, product_uuid: str, user_and_tokens: dict = Depends(get_current_user)):
    product = await get_product(product_uuid)
    context = {
        "page_title": f'Товар {product["title"]}',
        'user': user_and_tokens,
        "product": product
    }

    response = templates.TemplateResponse(request=request, name='product_details.html', context=context)
    set_cookies(response, user_and_tokens)
    return response


@router.post("/register")
@router.get("/register")
async def register(request: Request, email: str = Form(""), name: str = Form(""), password: str = Form("")):
    # print(request.__dict__)

    context = {
        "page_title": 'register'
    }
    if request.method == "GET":
        response = templates.TemplateResponse(request=request, name='register.html', context=context)
        return response

    # POST
    response = await register_user(email=email, name=name, password=password)

    if response.status_code == status.HTTP_201_CREATED:
        login_response = await login_user(email=email, password=password)
        tokens = login_response.json()

        redirect_response =  RedirectResponse(request.url_for("index"), status_code=status.HTTP_303_SEE_OTHER)
        set_cookies(redirect_response, tokens)
        return redirect_response

    elif response.status_code == status.HTTP_409_CONFLICT:
        context['name'] = name
        context['email'] = email
        context['error_msg'] = "Користувач з даним email вже зареєстрований. Перевірте дані та спробуйте знову"


        response = templates.TemplateResponse(request=request, name='register.html', context=context, status_code=400)
        return response


@router.post("/login")
async def login_post(request: Request, email: str = Form(), password: str = Form()):
    login_response = await login_user(email=email, password=password)
    if login_response.status_code == status.HTTP_200_OK:
        tokens = login_response.json()

        redirect_response = RedirectResponse(request.url_for("index"), status_code=status.HTTP_303_SEE_OTHER)
        set_cookies(redirect_response, tokens)
        return redirect_response

    context = {
        "page_title": 'login - retry',
        'error_msg': "Щось не так",
        'email': email
    }

    response = templates.TemplateResponse(request=request, name='login.html', context=context)
    return response


@router.get("/login")
async def login(request: Request):

    context = {
        "page_title": 'login'
    }

    response = templates.TemplateResponse(request=request, name='login.html', context=context)
    return response


@router.get("/logout")
async def logout(request: Request):

    redirect_response =  RedirectResponse(request.url_for("index"), status_code=status.HTTP_303_SEE_OTHER)
    delete_cookies(redirect_response)
    return redirect_response