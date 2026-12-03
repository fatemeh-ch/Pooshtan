from django import forms


class CheckoutForm(forms.Form):
    """
    Validates customer information and payment receipt
    submitted through the checkout form.
    """

    recipient_first_name = forms.CharField(
        max_length=150,
        label='نام گیرنده',
        widget=forms.TextInput(attrs={
            'class': 'text-input',
            'placeholder': 'نام خود را وارد کنید',
            'autocomplete': 'given-name',
        }),
        error_messages={
            'required': 'وارد کردن نام گیرنده الزامی است.',
            'max_length': 'نام واردشده بیش از حد طولانی است.',
        }
    )

    recipient_last_name = forms.CharField(
        max_length=150,
        label='نام خانوادگی گیرنده',
        widget=forms.TextInput(attrs={
            'class': 'text-input',
            'placeholder': 'نام خانوادگی خود را وارد کنید',
            'autocomplete': 'family-name',
        }),
        error_messages={
            'required': 'وارد کردن نام خانوادگی الزامی است.',
            'max_length': 'نام خانوادگی واردشده بیش از حد طولانی است.',
        }
    )

    phone_number = forms.RegexField(
        regex=r'^09\d{9}$',
        max_length=11,
        label='شماره تماس',
        widget=forms.TextInput(attrs={
            'class': 'text-input',
            'placeholder': 'مثال: 09123456789',
            'type': 'tel',
            'autocomplete': 'tel',
            'dir': 'rtl',
        }),
        error_messages={
            'required': 'وارد کردن شماره تماس الزامی است.',
            'invalid': 'شماره تماس باید با 09 شروع شود و 11 رقم داشته باشد.',
        }
    )

    province = forms.CharField(
        max_length=100,
        label='استان',
        widget=forms.TextInput(attrs={
            'class': 'text-input',
            'placeholder': 'نام استان را وارد کنید',
            'autocomplete': 'address-level1',
        }),
        error_messages={
            'required': 'وارد کردن استان الزامی است.',
        }
    )

    city = forms.CharField(
        max_length=100,
        label='شهر',
        widget=forms.TextInput(attrs={
            'class': 'text-input',
            'placeholder': 'نام شهر را وارد کنید',
            'autocomplete': 'address-level2',
        }),
        error_messages={
            'required': 'وارد کردن شهر الزامی است.',
        }
    )

    full_address = forms.CharField(
        label='آدرس کامل',
        widget=forms.Textarea(attrs={
            'class': 'text-input',
            'placeholder': 'آدرس خود را به طور کامل وارد کنید...',
            'rows': 4,
            'autocomplete': 'street-address',
        }),
        error_messages={
            'required': 'وارد کردن آدرس الزامی است.',
        }
    )

    postal_code = forms.RegexField(
        regex=r'^\d{10}$',
        max_length=10,
        label='کد پستی',
        widget=forms.TextInput(attrs={
            'class': 'text-input',
            'placeholder': 'مثال: 1234567890',
            'inputmode': 'numeric',
            'dir': 'rtl',
        }),
        error_messages={
            'required': 'وارد کردن کد پستی الزامی است.',
            'invalid': 'کد پستی باید شامل ۱۰ رقم باشد.',
        }
    )

    receipt_image = forms.ImageField(
        label='تصویر رسید پرداخت',
        widget=forms.FileInput(attrs={
            'class': 'receipt-file-input',
            'accept': '.jpg,.jpeg,.png',
        }),
        error_messages={
            'required': 'بارگذاری تصویر رسید پرداخت الزامی است.',
            'invalid': 'فایل انتخاب‌شده تصویر معتبری نیست.',
        }
    )

    def clean_receipt_image(self):
        """
        Validates the uploaded payment receipt image size.
        """

        image = self.cleaned_data['receipt_image']

        max_size = 5 * 1024 * 1024

        if image.size > max_size:
            raise forms.ValidationError(
                'حجم تصویر رسید نباید بیشتر از ۵ مگابایت باشد.'
            )

        return image
