from brain import web3_integration as w

print("sel balanceOf:", w.function_selector("balanceOf(address)"))
print("sel transfer:", w.function_selector("transfer(address,uint256)"))
print("sel latestRoundData:", w.function_selector("latestRoundData()"))
print("sel slot0:", w.function_selector("slot0()"))
print("sel decimals:", w.function_selector("decimals()"))
print("sel totalSupply:", w.function_selector("totalSupply()"))
print("sel resolver:", w.function_selector("resolver(bytes32)"))
print("sel getReserveData:", w.function_selector("getReserveData(address)"))
print("sel exchangeRateStored:", w.function_selector("exchangeRateStored()"))
print("namehash(eth):", w.ens_namehash("eth"))
print("namehash(vitalik.eth):", w.ens_namehash("vitalik.eth"))
print("namehash(empty):", w.ens_namehash(""))
for a in ["1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb",
          "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4", "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",
          "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy"]:
    print(a[:14], w.bitcoin_validate_address(a))
print("sol valid:", w.solana_validate_address("11111111111111111111111111111111"))
print("sol invalid:", w.solana_validate_address("not-a-pubkey"))
print("encode balanceOf:", w.encode_call("balanceOf(address)", ["0x000000000000000000000000000000000000dEaD"]))
