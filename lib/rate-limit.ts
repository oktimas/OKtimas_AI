/**
 * RateLimit — Simple in-memory rate limiter for API endpoints
 * Production: use Redis-backed rate limiter
 */

export class RateLimit {
    private requests: Map<string, { count: number; resetTime: number }> = new Map();

    /**
     * Check if request is allowed
     * @param key Rate limit key (e.g., IP + endpoint)
     * @param limit Max requests per window
     * @param windowMs Window size in milliseconds
     * @returns { allowed: boolean, remaining: number, resetTime: number }
     */
    check(key: string, limit: number = 100, windowMs: number = 60000): {
        allowed: boolean;
        remaining: number;
        resetTime: number;
    } {
        const now = Date.now();
        const record = this.requests.get(key);

        if (!record || now > record.resetTime) {
            this.requests.set(key, { count: 1, resetTime: now + windowMs });
            return { allowed: true, remaining: limit - 1, resetTime: now + windowMs };
        }

        if (record.count >= limit) {
            return { allowed: false, remaining: 0, resetTime: record.resetTime };
        }

        record.count++;
        return { allowed: true, remaining: limit - record.count, resetTime: record.resetTime };
    }

    /**
     * Reset rate limit for a key
     */
    reset(key: string): void {
        this.requests.delete(key);
    }
}

export const rateLimiter = new RateLimit();