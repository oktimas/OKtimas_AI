/**
 * i18n — Internationalization for English and Urdu (RTL)
 */

const translations: Record<string, Record<string, string>> = {
    en: {
        'app.title': 'OKTIMAS Action History',
        'app.subtitle': 'Complete audit trail of everything OKTIMAS does',
        'nav.timeline': 'Timeline',
        'nav.permissions': 'Permissions',
        'nav.settings': 'Settings',
        'nav.summary': 'Summary',
        'timeline.title': 'Action Timeline',
        'timeline.empty': 'No actions recorded yet',
        'timeline.loading': 'Loading actions...',
        'timeline.error': 'Failed to load actions',
        'filter.date': 'Date Range',
        'filter.tool': 'Tool',
        'filter.status': 'Status',
        'filter.risk': 'Risk Level',
        'filter.permission': 'Permission',
        'filter.keyword': 'Search...',
        'status.pending': 'Pending',
        'status.success': 'Success',
        'status.failed': 'Failed',
        'status.denied': 'Denied',
        'status.cancelled': 'Cancelled',
        'status.undone': 'Undone',
        'risk.low': 'Low',
        'risk.medium': 'Medium',
        'risk.high': 'High',
        'risk.critical': 'Critical',
        'permission.active': 'Active',
        'permission.expired': 'Expired',
        'permission.revoked': 'Revoked',
        'dashboard.actions_today': 'Actions Today',
        'dashboard.denied_attempts': 'Denied Attempts',
        'dashboard.high_risk': 'High-Risk Actions',
        'dashboard.permissions_expiring': 'Permissions Expiring',
        'kill_switch.title': 'Kill Switch',
        'kill_switch.active': 'OKTIMAS is Paused',
        'kill_switch.inactive': 'OKTIMAS is Active',
        'kill_switch.activate': 'Activate Kill Switch',
        'kill_switch.deactivate': 'Deactivate Kill Switch',
        'undo.title': 'Undo Action',
        'undo.confirm': 'Are you sure you want to undo this action?',
        'undo.irreversible': 'Cannot be undone',
        'alert.title': 'Alerts',
        'alert.acknowledge': 'Acknowledge',
        'export.title': 'Export History',
        'export.csv': 'CSV',
        'export.json': 'JSON',
        'export.pdf': 'PDF',
        'log.verified': 'Log Verified',
        'log.unverified': 'Log Unverified',
        'settings.title': 'Settings',
        'settings.language': 'Language',
        'settings.theme': 'Theme',
        'settings.retention': 'Retention Policy',
        'settings.delete_history': 'Delete My History',
        'common.save': 'Save',
        'common.cancel': 'Cancel',
        'common.delete': 'Delete',
        'common.revoke': 'Revoke',
        'common.copy': 'Copy',
        'common.close': 'Close',
        'common.ok': 'OK',
        'error.generic': 'An error occurred',
        'error.not_found': 'Not found',
        'error.permission_denied': 'Permission denied'
    },
    ur: {
        'app.title': 'OKTIMAS ایکشن ہسٹری',
        'app.subtitle': 'OKTIMAS کی سب کارروائیوں کا مکمل آڈٹ ریکارڈ',
        'nav.timeline': 'ٹائم لائن',
        'nav.permissions': 'اجازتیں',
        'nav.settings': ' سیٹنگز',
        'nav.summary': 'خلاصہ',
        'timeline.title': 'عمل کی ٹائم لائن',
        'timeline.empty': 'ابھی تک کوئی عمل ریکارڈ نہیں ہوا',
        'timeline.loading': 'عمل لوڈ ہو رہے ہیں...',
        'timeline.error': 'عمل لوڈ کرنے میں ناکامی',
        'filter.date': 'تاریخ کی حد',
        'filter.tool': 'تول',
        'filter.status': 'حالت',
        'filter.risk': 'خطر کی سطح',
        'filter.permission': 'اجازت',
        'filter.keyword': 'تلاش کریں...',
        'status.pending': 'موصول ہے',
        'status.success': 'کامرانی',
        'status.failed': 'ناکام',
        'status.denied': 'مسترد',
        'status.cancelled': 'منسوخ',
        'status.undone': 'واپس',
        'risk.low': 'کم',
        'risk.medium': 'درمیانہ',
        'risk.high': 'زیادہ',
        'risk.critical': 'نازک',
        'permission.active': 'فعال',
        'permission.expired': 'مُنتہی',
        'permission.revoked': 'منسوخ شدہ',
        'dashboard.actions_today': 'آج کے عمل',
        'dashboard.denied_attempts': 'مسترد کوششیں',
        'dashboard.high_risk': 'زیادہ خطر والے عمل',
        'dashboard.permissions_expiring': 'مُنتہی ہونے والی اجازتیں',
        'kill_switch.title': 'کیل SWITCH',
        'kill_switch.active': 'OKTIMAS روکا گیا',
        'kill_switch.inactive': 'OKTIMAS فعال ہے',
        'kill_switch.activate': 'کیل SWITCH فعال کریں',
        'kill_switch.deactivate': 'کیل SWITCH ناکمرہ کریں',
        'undo.title': 'عمل واپس لیں',
        'undo.confirm': 'کیا آپ واقعی اس عمل کو واپس لینا چاہتے ہیں؟',
        'undo.irreversible': 'واپس نہیں کیا جا سکتا',
        'alert.title': 'Alerts',
        'alert.acknowledge': 'تقریب',
        'export.title': 'ہسٹری برآمد کریں',
        'export.csv': 'CSV',
        'export.json': 'JSON',
        'export.pdf': 'PDF',
        'log.verified': 'لاگ تصدیق شدہ',
        'log.unverified': 'لاگ تصدیق شدہ نہیں',
        'settings.title': 'سیٹنگز',
        'settings.language': 'زبان',
        'settings.theme': 'تھیم',
        'settings.retention': 'رintonishن پالیسی',
        'settings.delete_history': 'میرا مٹانااريخ',
        'common.save': 'حفاظت کریں',
        'common.cancel': 'منسوخ کریں',
        'common.delete': 'مٹائیں',
        'common.revoke': 'منسوخ کریں',
        'common.copy': 'نکالیں',
        'common.close': 'بند کریں',
        'common.ok': 'ٹھیک ہے',
        'error.generic': 'ایک خطا ہوئی',
        'error.not_found': 'مِلنا نہیں',
        'error.permission_denied': 'اجازت نہیں'
    }
};

export class I18n {
    private currentLang: string = 'en';

    setLanguage(lang: string): void {
        if (translations[lang]) {
            this.currentLang = lang;
        }
    }

    getLanguage(): string {
        return this.currentLang;
    }

    t(key: string): string {
        return translations[this.currentLang]?.[key] || translations['en'][key] || key;
    }

    isRTL(): boolean {
        return this.currentLang === 'ur';
    }
}

export const i18n = new I18n();