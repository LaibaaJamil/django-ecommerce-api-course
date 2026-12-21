# Lesson 3: Uploading files (product pictures)

## What you will learn
How Django saves files that users upload, and how to **refuse bad files**.

## How it works here
- **Settings** (`storefront/settings/common.py`): `MEDIA_URL = '/media/'` is the web address of uploads, and
  `MEDIA_ROOT` is the folder on disk where they are saved (the `media/` folder, created automatically).
- **Model** (`store/models.py`): `ProductImage` has a `product` and an `image` (an `ImageField`).
  An `ImageField` also checks that the upload is **really a picture**.
- **Validator** (`store/validators.py`): rejects files bigger than 50 KB. Change `MAX_FILE_SIZE_KB` to allow more.
- **API** (`store/views.py`, `ProductImageViewSet`): only admins can upload or delete. Everyone can look.
- **Admin** (`store/admin.py`): shows a small preview (thumbnail) of each picture.

## Try it: the easy way (admin panel)
1. Open <http://127.0.0.1:8000/admin/> and log in.
2. Go to **Products**, then click any product.
3. At the bottom, in **Product images**, click **Choose file**, pick a **small** picture (under 50 KB), and click **Save**.
4. A preview appears. Now open <http://127.0.0.1:8000/store/products/1/> (use your product's id). The `images` list shows the picture link.

## Try it: through the API (Postman)
1. Log in as an admin (see Lesson 1) and copy the token.
2. `POST http://127.0.0.1:8000/store/products/1/images/`
3. Headers: `Authorization: JWT <token>`
4. Body, choose **form-data** (not JSON): key `image`, type **File**, pick a small picture.
5. You get `201 Created`.

## What happens if you upload something bad?
| Upload | Answer |
|---|---|
| A picture bigger than 50 KB | `400`: "Files cannot be larger than 50KB!" |
| A text file renamed to `.png` | `400`: "Upload a valid image..." |
| A picture, but you are not an admin | `401` or `403` |

Next: [Lesson 4: Sending emails](04-sending-emails.md)
