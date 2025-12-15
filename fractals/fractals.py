
import pandas as pd
import numpy as np

from datetime import datetime
from datetime import timedelta

import requests
import json
import time
import random

FACTIONS = ['hexa', 'penta', 'quad', 'tri']
ATTRIBUTES = [
  'faction',
  'power', # ==100? 654; >90? 2870. <=20? 201.
  'purity', # >=.9999? 4 (all hexa); >=.9995? 25 (hexa and tri); >=.999? 50 (hexa and tri). <.4? 7; <.5? 139.
  'velocity', # >=400? 677; >343? 2226. <20? 381.
  'altitude', # >=18000? 11; >=17000? 37; >=16000? 183. <0? 11; <1000? 44.
  'spin' # >350? 18. ==0? 2; <1? 516.
]
# => search for power: <20 >=100
#              purity: <.4 >=9999
#
# subterrain ones (<0 altitude)
# static ones (no spin)
RANKS = ['pow_rank', 'pur_rank', 'vel_rank', 'alt_rank', 'spin_rank']

PAID = [
    # tri -- floor 0.60 (as of 1/15 2am)
    ["3FVDcX9yRcrhte9d6EtsbgtX1pfNAFsyvqAKhrjMuchA", 1.39], # (top1000 rank, top200 pur)
    ["4BvuFuL4BP74sFTCQcA7hYaxFKaDPqF1NywBT3kpuLgb", 2.00], # (top100 alt)
    ["4FVZQTj6G5FA7eH2PRK4TYyoVF5ZXjjkX1LZiSEBk3Sr", 1.49], # (top300 pur)
    ["5F6swhaj3CiGMte3B5efwjwQPZF5TTyqmycKaw437mPJ", 0.00], # free
    ["5pLVyw7ahSvobypZ7NXWJGwZTxYiCDw8VSrcyMtsyKGz", 0.70],
    ["5Q2oz38fTyEKUAk8oeBmnfYR4uqwpvkSm7kzRe5QgAgZ", 0.00], # free
    ["5wozJAphHq8d1HHFXnGPWFPp1hj8TryTxMHRn8youPmZ", 0.69],
    ["6nqbdzRprHdHygcsm6KqxAugaekRKAZVQGTBeq4xgimp", 3.00], # (top100 pur)
    ["8e7qPd9n2UBJkD71nn1pAHA49V2VBYW4eadnebyFGeQ9", 0.00], # free
    ["9edmY19nmXHaym641Hprfo6XRrUYZF2BZhVCuJW31ppF", 0.00], # free
    ["AhaJg5VR4wXywPNg3hk3em5h2BQxSEDNcUkXwwm1UE16", 0.68], # naleno
    ["BekUhdjRKGevGYtaEfWBG8pcKZqDqzbBXD81XAiTtTng", 0.00], # free
    ["C1p3V7FLVPFoK54An8ZmCHAWjFyFofxgdf4fpwXAkemC", 0.70],
    ["CpcBjy5Jt22bDDdx2SPgzYnxzQy1K8SBEMdc1u7Qy4LS", 0.00], # free
    ["CUjWNErmxnP4PdUvZEdkvhojtdxJvJymhAgTwKjb8SwC", 0.00], # free
    ["DFHsNNKBX41ECe2yyv1WTU1Std8EkxtBKYAhWo5jjroW", 1.00], # worst
    ["DWjCBq9YZwFiaBoHCfCcVhH2pkFc3KHCSoxGdbkM8wdV", 0.00], # free
    ["E2z9KQqT9auuEscZgLKeWbNFeEYTaZCDpnsqgg3GLQK2", 0.60], # worst
    ["EfKA3oWXqGx1jpaP13iwmgHgcYfg9SRFTfwnyRGh1Bqd", 0.00], # free
    ["FAw2ADjWh4KwD1aMd23TNAP2cS3Hy2xA7fJHebYQpm3H", 0.00], # free
    ["FGV1mT8TVPqp6g5TKKumT6jKrAaDMFSUBKDfaukA95Wm", 0.70],
    ["Gdk6oXF26tY5XNJPdQGptnjzxjcEAxkcNU14yuntrWzx", 3.49], # (top200 vel, SS)
    ["HE4bSXvp5XXX3uGihhGqWMUPCEg3qtbmYYTzi3jHFAWU", 1.80], # (8 SOL, "deez")
    ["HTYL39DTq4ZbKt2eQa8uadbU5cQRdKcjsoicgoykZh9u", 0.70],
    ["p78vGdvStxmwP7ivcNEcqpa3uN9eSk6k66zZNLAFuT1", 0.65], # worst


    # quad -- floor 1.20
    ["2FAkHFGEyA5bwVBxzTxYYubvkaxR8ynvipBQfgoMU42t", 5.00], # (SS)
    ["39rq5JXMJ6oKU8GwTxUyVbqJJnxBX7U8XDM8vFLPSC33", 7.00], # (top1000 rank)
    ["42tvVML5R1nkqn9RdhQGp7gV73WyKyumCgxcbJEBYrGe", 10.0], # (100 power)
    ["7oamycB6No59TYQBt7peSJG8kfY1CS5JXnoUDHB9K4X8", 0.00], # free
    ["CgwhXHidcefkggNFsxkbk8VPy8frp5UZAYbxxSp5YyAw", 9.00], # (top1000 rank, top100 rr)
    ["Hy3bGx3bEvUJ47gu1DwFJzU1Zt98S3VQ7gxGWSKfEhKU", 7.79], # (100 power)
    # penta -- floor 7.99
    ["CRh43Js7fCru1NmknJAj5CFDzkRjRNHe5vdp9edmKVrF", 0.00], # free
    ["HUFc3ai8APATBwZkoq3q5dgnJqqEQcbhmfDryCepGVV9", 12.50], # (top1000 rank, devil, SS)
    # hexa -- floor 50.00
    ["SS32tQYhtEsBnLxZmEePfVHxr9iRTT6pvJ346MjLfZX",  52.00]
  ]

SOLD = [
    # tri -- floor 0.60 (as of 1/15 2am)
    ["Fy8tmMKybcfRH6VutwjBqoV4q2yRj3roMbto4KaFna4J", 0.60], # sold 0.75 (0.6825 net)
    ["9RzanenAADnVb2i1SJ4GFuTBEXpDTppjB2GMGznqmjU4", 0.40], # sold 0.70 (0.6370 net)
  ]

"""
I have the following for sale (unlisted, send me PM):
High/Low ranks:
- Top10 in tri rank
- Top100 in quad rank
- Top200 in quad rank
- Top500 in penta rank (supersonic)
- Two Worst50 overall rank (tris)

High attributes:
- 90+ power hexa
- 100-power quad
- Top100 overall purity
- Top200 overall purity
- Top100 overall altitude
- Top200 overall velocity, tri supersonic
- quad supersonic
"""

# deprecated
def fetch_magic_eden(token):
  mp_base_url = 'https://magiceden.io/item-details'
  api_base_url = 'https://api-mainnet.magiceden.io/rpc/getNFTByMintAddress'
  url = f"{api_base_url}/{token}"
  #print(f"fetching {url}")
  r = requests.get(url)
  if r.status_code == 200:
    parsed = json.loads(r.content)
    price = parsed["results"]["price"]
    if price > 0:
      print(f"  for sale for {price} SOL!!!!! see it at {mp_base_url}/{token}")
      return (True, price, f"{mp_base_url}/{token}")
    else:
      print("  not for sale on MagicEden!")
  else:
    print(r.status_code)
    print(r.content)
  return (False, None, None)

def furl(token):
  mp_base_url = 'https://www.fractal.is/fractals/6000221733519360'
  return f"{mp_base_url}/{token}"

def fetch_fractal(token):
  mp_base_url = 'https://www.fractal.is/fractals/6000221733519360'
  api_base_url = 'https://fractal-core-grpc-server-rest-2-tmg6xh47ja-uc.a.run.app/marketplace/v1/token'
  url = f"{api_base_url}/{token}"
  #print(f"fetching {url}")
  name = ""
  r = requests.get(url)
  if r.status_code == 200:
    parsed = json.loads(r.content)
    name = parsed["token"]["metaplex"]["name"]
    if parsed["token"]["offer"]["forSale"]:
      price = int(parsed["token"]["offer"]["price"]) / 10**9
      print(f"  for sale for {price}!!!!! see it at {mp_base_url}/{token}")
      return (True, name, price, f"{mp_base_url}/{token}")
    else:
      print("  not for sale on Fractal!")
  else:
    print(r.status_code)
    print(r.content)
  return (False, name, None, None)

def load_and_rank():

  pd.set_option('display.max_colwidth', None)

  fractals = pd.read_csv('fractal.csv')
  fractals.drop(columns='image', inplace=True)

  fractals["pow_rank"] = fractals.power.rank(ascending=False, method='min').astype('int64')
  fractals["pur_rank"] = fractals.purity.rank(ascending=False, method='min').astype('int64')
  fractals["vel_rank"] = fractals.velocity.rank(ascending=False, method='min').astype('int64')
  fractals["alt_rank"] = fractals.altitude.rank(ascending=False, method='min').astype('int64')
  fractals["spin_rank"] = fractals.spin.rank(ascending=False, method='min').astype('int64')

  fractals['rank_sum'] = fractals['pow_rank'] + fractals['pur_rank'] + fractals['alt_rank'] + fractals['vel_rank'] + fractals['spin_rank']
  fractals['rank'] = fractals.rank_sum.rank(method='min').astype('int64')

  fractals['rr_sum'] = fractals['pow_rank']*100 + fractals['pur_rank']*80 + fractals['alt_rank']*10 + fractals['vel_rank']*20
  fractals['rr'] = fractals.rr_sum.rank(method='min').astype('int64')

  fractals.sort_values('rank', inplace=True)

  #print(fractals[fractals.power == 100])

  franks = []
  for faction in FACTIONS:
    frank = fractals[fractals.faction == faction].rank_sum.rank(method='min')
    franks.append(frank)
    #rank_sum = None
    #for attr in ['power', 'purity', 'velocity', 'altitude', 'spin']:
    #  if rank_sum is None:
    #    rank_sum = fractals[fractals.faction == faction][attr].rank(ascending=False, method='min')
    #  else:
    #    rank_sum += fractals[fractals.faction == faction][attr].rank(ascending=False, method='min')

    #franks.append(rank_sum.rank(method='min'))

  fractals['frank'] = pd.concat(franks).astype('int64')
  fractals.drop(columns=['rank_sum', 'rr_sum'], inplace=True)

  offers = pd.read_csv('fractal_offers.csv', dtype={'fname': 'string'})
  fractals = pd.merge(fractals, offers[['tokenAddress', 'fname', 'price', 'last_offer_ts', 'last_check_ts']], on='tokenAddress', how='left')
  fractals['price'] = fractals.price.round(2)

  #pd.set_option('display.max_rows', 300)
  print(fractals.head(300))

  return fractals

def find_on_sale(token):
  (found, name, price, url) = fetch_fractal(token)
  if found:
    return (found, name, price, url)
  return (False, name, None, None)
  #else:
  #  return fetch_magic_eden(token)

def find_supersonics_on_sale(fractals):
  speed_of_sound = 343
  n = 0
  print(f"there are {fractals[fractals.velocity > speed_of_sound].tokenAddress.count()} NFTs with supersonic speed")
  for token in fractals[fractals.velocity > speed_of_sound].tokenAddress:
    if n > 3000:
      break
    find_on_sale(token)
    time.sleep(1 + random.randint(0, 10)/10)
    n += 1

  pass

def find_good(fractals):
  # By faction
  for f in FACTIONS:
    find_good_ranks(fractals, 'frank', 100, faction=f) # by faction

  # Overall (unstable by faction)
  find_good_ranks(fractals, 'rank', 500)
  find_good_ranks(fractals, 'rr', 100)
  find_good_ranks(fractals, 'rank', 100, asc=False) # worst

  # Overall, but will be stable by faction
  find_good_ranks(fractals, 'pow_rank', 654) # 100-power
  find_good_ranks(fractals, 'pur_rank', 200)
  find_good_ranks(fractals, 'vel_rank', 200)
  find_good_ranks(fractals, 'alt_rank', 200)

  find_good_ranks(fractals, 'alt_rank', 20, asc=False) # worst
  find_good_ranks(fractals, 'spin_rank', 20, asc=False) # worst


def update_owned(fractals):
  for p in PAID:
    now = datetime.now()
    (found, name, price, url) = find_on_sale(p[0])
    if found:
      fractals.loc[fractals.tokenAddress == p[0], 'price'] = price
      fractals.loc[fractals.tokenAddress == p[0], 'last_offer_ts'] = now
    fractals.loc[fractals.tokenAddress == p[0], 'fname'] = name
    fractals.loc[fractals.tokenAddress == p[0], 'last_check_ts'] = now
  fractals.to_csv('fractal_offers.csv', index=False)

def find_good_ranks(fractals, attr, num, faction=None, asc=True, hours=5):
  #fractals['price'] = 0
  #fractals['last_offer_ts'] = 0
  #fractals['last_check_ts'] = 0

  view = fractals
  if faction:
    view = fractals[fractals.faction == faction]

  save_every = 10
  n = 1
  for i, r in view.sort_values(attr, ascending=asc).head(num).iterrows():
    id = r.tokenAddress if pd.isnull(r.fname) else r.fname.ljust(10, ' ')
    print(f"Checking by {attr}: \"{id}\" | {r['faction']} | rank {int(r['rank'])} | rr {int(r['rr'])} | frank {int(r['frank'])} | pow {r['power']} ({int(r['pow_rank'])}) | pur {r['purity']} ({int(r['pur_rank'])}) | vel {r['velocity']} ({int(r['vel_rank'])}) | alt {r['altitude']} ({int(r['alt_rank'])}) | spin {r['spin']} ({int(r['spin_rank'])}) ")
    now = datetime.now()
    if isinstance(r['last_check_ts'], str) and r['last_check_ts'] != '0':
      last = datetime.fromisoformat(r['last_check_ts'])
      if last + timedelta(hours=hours) < now:
        print(f"  Found stale last checked time ({last}). Rechecking")
      else:
        print("  Checked recently. skipping")
        continue

    (found, name, price, url) = find_on_sale(r['tokenAddress'])
    if found:
      fractals.at[i, 'price'] = price
      fractals.at[i, 'last_offer_ts'] = now
    fractals.at[i, 'last_check_ts'] = now
    fractals.at[i, 'fname'] = name

    if n % save_every == 0:
      fractals.to_csv('fractal_offers.csv', index=False)
      print("saved progress!")
    
    n += 1
    time.sleep(0.5 + random.randint(0, 10)/10)

  fractals.to_csv('fractal_offers.csv', index=False)
  print("saved progress!")


def display(fractals):
  fractals = merge_owned(fractals)

  fractals['url'] = 'https://www.fractal.is/fractals/6000221733519360/' + fractals.tokenAddress
  #print(fractals.head(1))
  #fractals.rename(columns={'price': 'pr'}, inplace=True)

  show(fractals, 'price')
  show(fractals, 'rank')
  show(fractals, 'rr')

  for f in FACTIONS:
    show(fractals[fractals.faction == f], 'frank')

  show(fractals, 'pow_rank', attr2='price')
  show(fractals, 'pur_rank')
  show(fractals, 'alt_rank')
  show(fractals, 'vel_rank')

  show(fractals, 'rank', ascend=False)
  show(fractals, 'alt_rank', ascend=False)
  show(fractals, 'spin_rank', ascend=False)

  print("\n\n=== OWNED ===")
  owned = fractals[fractals['paid'] >= 0].drop(columns=['url', 'last_check_ts', 'last_offer_ts'])
  print(owned.to_string(index=False))
  owned.to_csv('owned.csv')


def merge_owned(fractals):
  ownedf = pd.DataFrame(PAID, columns=['tokenAddress', 'paid'])
  #print(ownedf)

  fractals = pd.merge(fractals, ownedf, on='tokenAddress', how='left')
  return fractals


def show(fractals, attr, ascend=True, gt_limit=99000, lt_limit=1000, attr2=None):
  buy = ['last_check_ts', 'last_offer_ts', 'spin_rank', 'tokenAddress', 'purity', 'velocity', 'power']
  analyze = ['spin_rank', 'spin', 'url', 'tokenAddress']
  by = [attr]
  if attr2 is not None:
    by.append(attr2)

  pd.set_option('display.max_rows', 200)

  print(f"\n\n========== SORTED BY {attr} ({'ascend' if ascend else 'desc'}) =========")
  have_price = fractals[((fractals.price > 0) & (fractals.price < 100)) | (fractals.paid > 0)]
  have_recent_price = have_price[(have_price.last_check_ts == have_price.last_offer_ts) | (fractals.paid > 0)]

  if ascend:
    print(have_recent_price[(fractals[attr] < lt_limit) | (fractals.paid > 0)].sort_values(by, ascending=ascend).drop(columns=buy).to_string(index=False))
  else:
    print(have_recent_price[(fractals[attr] > gt_limit) | (fractals.paid > 0)].sort_values(by, ascending=ascend).drop(columns=buy).to_string(index=False))


# Find top 100 in rank, power, purity, velocity, altitude, and spin, in that order.
fractals = load_and_rank()
#print(fractals[fractals.tokenAddress == "AjaSAUWexAw19CTLu9DFNAejtbXUeJwg99rTfhQiNnka"])
#update_owned(fractals)
find_good(fractals)
display(fractals)

#print(fractals.sort_values('rank', ascending=False).drop(columns=['tokenAddress', 'last_check_ts']).head(20))
#pd.set_option('display.max_rows', 700)
#print(fractals.sort_values('spin', ascending=False).drop(columns=['tokenAddress', 'last_check_ts']).head(700))

# ideas: better rr rank, lowest per attribute...
