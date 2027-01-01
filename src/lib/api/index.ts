// API client. Tasks: U-02, U-05.

/** Every key starts with network, contract and account, so accounts never share data. */
export function queryKey(network: string, contract: string, account: string, ...rest: string[]) {
  return [network, contract, account, ...rest] as const;
}
