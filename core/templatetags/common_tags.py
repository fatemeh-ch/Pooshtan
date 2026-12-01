from django import template

register = template.Library()


@register.inclusion_tag('toast-messages.html', takes_context=True)
def show_toast_messages(context):
    """
    Displays Django messages as toast notifications.
    """

    return {
        'messages': context['messages']
    }