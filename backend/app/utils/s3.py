import aioboto3
import asyncio
from fastapi import APIRouter, status, Depends, Request, HTTPException, Path, Form, UploadFile, File
from settings import settings


class S3Storage:
    def __init__(self):
        self.session = aioboto3.Session()
        self.bucket = 'images'

    async def upload_files(
            self,
            files: list[UploadFile] | UploadFile,
            uuid_data: str = '',
            root_dir: str = 'products',
    ):
        if not isinstance(files, list):
            files = [files]

        urls = []
        tasks = []

        async with self.session.client(
                service_name='s3',
                endpoint_url=settings.AWS_ENDPOINT_URL_S3,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
        ) as s3_client:
            for file in files:
                file.file.seek(0)

                obj_name = f"{root_dir}/{uuid_data}/{file.filename}"

                tasks.append(
                    s3_client.upload_fileobj(
                        file.file,
                        self.bucket,
                        obj_name
                    )
                )
                url = f'{settings.AWS_ENDPOINT_URL_S3}/{self.bucket}/{obj_name}'
                urls.append(url)

            await asyncio.gather(*tasks)

        return urls


s3_storage = S3Storage()
