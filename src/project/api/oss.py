import alibabacloud_oss_v2 as oss
from fastapi import APIRouter, HTTPException
from datetime import timedelta
import os
from typing import Optional

router = APIRouter()

# 从环境变量中加载凭证信息，用于身份验证
credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()
# 加载 SDK 的默认配置，并设置凭证提供者
cfg = oss.config.load_default()
cfg.credentials_provider = credentials_provider
# 方式一：只填写 Region（推荐）
# 必须指定 Region ID，SDK 会根据 Region 自动构造 HTTPS 访问域名
cfg.region = 'cn-beijing' 

# 使用配置好的信息创建 OSS 客户端
client = oss.Client(cfg)

OSS_ENDPOINT = os.getenv("OSS_ENDPOINT", "oss-cn-beijing.aliyuncs.com")
OSS_BUCKET = os.getenv("OSS_BUCKET")

CONTENT_TYPE_MAP = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "gif": "image/gif",
    "webp": "image/webp",
    "bmp": "image/bmp",
    "tiff": "image/tiff",
    "svg": "image/svg+xml",
}

@router.get("/oss/presign")
def get_upload_presigned_url(filename: Optional[str] = None):
    '''获取上传签名 URL'''
    if not filename:
        raise HTTPException(status_code=400, detail="filename parameter is required")
    
    if not OSS_BUCKET:
        raise HTTPException(status_code=500, detail="OSS_BUCKET environment variable is not set")
    
    ext = filename.split(".")[-1].lower() if "." in filename else "jpg"
    content_type = CONTENT_TYPE_MAP.get(ext, "application/octet-stream")
    
    try:
        pre_result = client.presign(oss.PutObjectRequest(
            bucket=OSS_BUCKET,
            key=filename, 
            content_type=content_type,
        ), expires=timedelta(minutes=60))

        return {
            "uploadUrl": pre_result.url.strip('"'),
            "contentType": content_type,
            "accessUrl": f"https://{OSS_BUCKET}.{OSS_ENDPOINT}/{filename}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OSS presign failed: {str(e)}")