/**
 * RedactionService — Automatically masks sensitive data before storage
 * Never stores raw secrets, passwords, API keys, tokens, or PII
 */

export class RedactionService {
    private rules: RegExpRule[];

    constructor() {
        this.rules = [
            { name: 'password', pattern: /(password|passwd|pwd|secret)[\s]*:[\s]*["']?([^"'\s,}]+)/gi, replacement: '$1: ***REDACTED***' },
            { name: 'api_key', pattern: /(api[_-]?key|apikey|api_secret)[\s]*:[\s]*["']?([A-Za-z0-9_-]{10,})/gi, replacement: '$1: ***REDACTED***' },
            { name: 'token', pattern: /(bearer|token|auth)[\s]+([A-Za-z0-9_.\-]{10,})/gi, replacement: '$1 ***REDACTED***' },
            { name: 'credit_card', pattern: /\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b/g, replacement: '****-****-****-****' },
            { name: 'email', pattern: /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g, replacement: '***@***REDACTED***' },
            { name: 'phone', pattern: /\b\d{3}[-.]?\d{3}[-.]?\d{4}\b/g, replacement: '***-***-****' },
            { name: 'ssn', pattern: /\b\d{3}-\d{2}-\d{4}\b/g, replacement: '***-**-****' },
            { name: 'private_key', pattern: /-----BEGIN [A-Z ]+PRIVATE KEY-----([\s\S]*?)-----END [A-Z ]+PRIVATE KEY-----/g, replacement: '-----BEGIN PRIVATE KEY-----\n***REDACTED***\n-----END PRIVATE KEY-----' },
        ];
    }

    /**
     * Redact sensitive data from an object or string
     * @param data Data to redact
     * @returns Redacted data
     */
    redact(data: any): any {
        if (data === undefined || data === null) return data;

        if (typeof data === 'string') {
            return this.redactString(data);
        }

        if (Array.isArray(data)) {
            return data.map(item => this.redact(item));
        }

        if (typeof data === 'object') {
            const result: any = {};
            for (const [key, value] of Object.entries(data)) {
                result[key] = this.redact(value);
            }
            return result;
        }

        return data;
    }

    /**
     * Redact a string value
     */
    private redactString(str: string): string {
        let result = str;
        for (const rule of this.rules) {
            result = result.replace(rule.pattern, rule.replacement);
        }
        return result;
    }

    /**
     * Check if data contains secrets that should not be stored
     * @param data Data to check
     * @returns Array of detected secret types
     */
    detectSecrets(data: any): string[] {
        const found: string[] = [];
        const str = typeof data === 'string' ? data : JSON.stringify(data);

        for (const rule of this.rules) {
            if (rule.pattern.test(str)) {
                found.push(rule.name);
            }
        }

        return found;
    }

    /**
     * Add a custom redaction rule
     * @param name Rule name
     * @param pattern Regex pattern
     * @param replacement Replacement string
     */
    addRule(name: string, pattern: RegExp, replacement: string): void {
        this.rules.push({ name, pattern, replacement });
    }
}

interface RegExpRule {
    name: string;
    pattern: RegExp;
    replacement: string;
}