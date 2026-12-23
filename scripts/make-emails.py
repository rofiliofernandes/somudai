#!/usr/bin/env python3
"""Writes the sign-in emails to supabase/templates/.

Paste each one into Supabase > Authentication > Emails. Supabase fills in
{{ .ConfirmationURL }} and {{ .SiteURL }}; the pictures are served by our own
site from public/email/, so the Site URL must be the live address.
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'supabase', 'templates')
FONT = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def email(preheader, heading, lead, button):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>{heading}</title>
</head>
<body style="margin:0;padding:0;background-color:#E9EFEC;">
<div style="display:none;max-height:0;overflow:hidden;">{preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#E9EFEC">
<tr><td align="center" style="padding:32px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#FAFAF8" style="max-width:560px;border-radius:20px;overflow:hidden;font-family:{FONT};">
<tr><td bgcolor="#FAFAF8" style="line-height:0;font-size:0;">
<img src="{{{{ .SiteURL }}}}/email/shore.jpg" width="560" alt="People hand in hand along a beach, seen from above" style="display:block;width:100%;height:auto;border:0;border-radius:20px 20px 0 0;font-size:15px;line-height:22px;color:#6B6B66;">
</td></tr>
<tr><td style="padding:20px 36px 0 36px;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td style="padding-right:9px;line-height:0;"><img src="{{{{ .SiteURL }}}}/email/mark.png" width="28" height="17" alt="" style="display:block;border:0;"></td>
<td style="font-family:{FONT};font-size:17px;line-height:22px;font-weight:600;color:#111111;">Somudai</td>
</tr></table>
</td></tr>
<tr><td style="padding:28px 36px 0 36px;font-family:{FONT};">
<h1 style="margin:0;font-size:32px;line-height:37px;font-weight:600;letter-spacing:-0.8px;color:#111111;">{heading}</h1>
<p style="margin:14px 0 0 0;font-size:16px;line-height:24px;color:#55554F;">{lead}</p>
</td></tr>
<tr><td style="padding:28px 36px 0 36px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td align="center" bgcolor="#111111" style="border-radius:999px;">
<a href="{{{{ .ConfirmationURL }}}}" style="display:block;padding:16px 24px;font-family:{FONT};font-size:17px;line-height:22px;font-weight:600;color:#FFFFFF;text-decoration:none;border-radius:999px;">{button}</a>
</td></tr></table>
</td></tr>
<tr><td style="padding:20px 36px 36px 36px;font-family:{FONT};font-size:14px;line-height:21px;color:#6B6B66;">
Open this in the same browser or phone where you asked for it. The link works once, and only for a short time.
</td></tr>
</table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px;">
<tr><td style="padding:20px 36px 0 36px;font-family:{FONT};font-size:13px;line-height:19px;color:#5C6561;">
Didn&#39;t ask to sign in? You can ignore this email. Nobody can get in without the link.
</td></tr>
</table>
</td></tr>
</table>
</body>
</html>
'''


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, args in {
        'confirm-signup.html': ('Confirm your email and see what matters near you.', 'You&#39;re almost in',
                                'Confirm your email, then choose the matters you care about. We&#39;ll show you what&#39;s happening near you.', 'Confirm my email'),
        'magic-link.html': ('Your link to sign in to Somudai.', 'Welcome back',
                            'Here&#39;s your link to sign in. No password needed.', 'Sign in to Somudai'),
    }.items():
        with open(os.path.join(OUT, name), 'w') as f:
            f.write(email(*args))
        print('supabase/templates/' + name)
