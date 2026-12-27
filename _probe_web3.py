from Crypto.Hash import keccak
k = keccak.new(digest_bits=256)
k.update(b"balanceOf(address)")
print("selector:", "0x" + k.hexdigest()[:8])
try:
    from solana.rpc.api import Client
    from solana.rpc.commitment import Confirmed
    import inspect
    print("solana Client init:", str(inspect.signature(Client.__init__))[:150])
    c = Client("https://api.mainnet-beta.solana.com")
    print("solana methods:", [m for m in dir(c) if m in ("get_balance", "get_slot", "get_account_info", "get_version", "get_latest_blockhash")])
except Exception as e:
    print("solana err", type(e).__name__, str(e)[:150])
try:
    from solders.pubkey import Pubkey
    print("Pubkey OK:", Pubkey.from_string("11111111111111111111111111111111"))
except Exception as e:
    print("pubkey err", e)
